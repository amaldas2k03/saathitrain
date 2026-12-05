from pydantic import BaseModel, ConfigDict, Field


class L10n(BaseModel):
    """Bilingual text. English is required; Hindi falls back to English in the UI."""

    en: str = Field(min_length=1)
    hi: str = ""


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)
