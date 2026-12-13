"""LLM call wrapper (token/latency logging) and DB-backed sliding-window rate limits."""

import logging
import time
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.errors import RateLimited
from app.llm.base import ChatMessage, LLMClient, LLMError, LLMResult
from app.models import LLMUsage
from app.repositories import roleplay as repo

log = logging.getLogger(__name__)


def check_rate_limit(
    db: Session,
    user_id: int,
    purpose: str,
    limit: int,
    window: timedelta,
    per_session: bool = False,
) -> None:
    now = datetime.now(UTC)
    count, oldest = repo.usage_in_window(db, user_id, purpose, now - window, per_session)
    if count < limit:
        return
    if oldest is not None and oldest.tzinfo is None:  # SQLite returns naive UTC
        oldest = oldest.replace(tzinfo=UTC)
    retry_after = int(((oldest or now) + window - now).total_seconds()) + 1
    raise RateLimited(
        f"Rate limit reached ({limit} per {int(window.total_seconds() // 60)} min). "
        f"Try again in {retry_after}s.",
        retry_after=max(retry_after, 1),
    )


def logged_call(
    db: Session,
    llm: LLMClient,
    *,
    user_id: int,
    session_id: int | None,
    purpose: str,
    messages: list[ChatMessage],
    temperature: float,
    json_mode: bool = False,
) -> LLMResult:
    """Call the LLM and record a usage row (also for failures). Commits the usage row."""
    start = time.perf_counter()
    usage = LLMUsage(
        user_id=user_id,
        session_id=session_id,
        purpose=purpose,
        provider=llm.provider,
        model=llm.model,
    )
    try:
        result = llm.chat(messages, temperature=temperature, json_mode=json_mode)
    except LLMError as e:
        usage.ok = False
        # Visible in host logs (e.g. Render). The message holds only status/network info, no keys.
        log.warning("%s call to %s/%s failed: %s", purpose, llm.provider, llm.model, e)
        raise
    else:
        usage.model = result.model
        usage.prompt_tokens = result.prompt_tokens
        usage.completion_tokens = result.completion_tokens
        return result
    finally:
        usage.latency_ms = int((time.perf_counter() - start) * 1000)
        db.add(usage)
        db.commit()
