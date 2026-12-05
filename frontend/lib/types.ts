export type L10n = { en: string; hi: string };
export type Role = "trainee" | "supervisor" | "admin";

export type User = {
  id: number;
  email: string;
  full_name: string;
  role: Role;
  supervisor_id: number | null;
};

export type TokenOut = { access_token: string; token_type: string; user: User };

export type LessonSummary = { id: number; position: number; title: L10n };
export type Lesson = LessonSummary & { module_id: number; body_md: L10n };

export type ModuleSummary = {
  id: number;
  slug: string;
  title: L10n;
  description: L10n;
  position: number;
  pass_threshold: number;
  lesson_count: number;
  question_count: number;
  passed: boolean;
  best_score: number | null;
};
export type ModuleDetail = ModuleSummary & { lessons: LessonSummary[] };

export type QuizQuestion = { id: number; prompt: L10n; options: L10n[] };
export type Quiz = { module_id: number; pass_threshold: number; questions: QuizQuestion[] };

export type QuestionResult = {
  question_id: number;
  chosen: number | null;
  correct_index: number;
  correct: boolean;
  explanation: L10n;
};
export type AttemptResult = {
  id: number;
  module_id: number;
  score_pct: number;
  passed: boolean;
  created_at: string;
  results: QuestionResult[];
};

export type Language = "en" | "hinglish";
export type Persona = {
  id: number;
  slug: string;
  name: string;
  age: number;
  summary: L10n;
  difficulty: number;
};
export type ChatMessage = { id: number; role: "trainee" | "client"; content: string; created_at: string };
export type Criterion =
  | "empathy"
  | "active_listening"
  | "open_questions"
  | "risk_screening"
  | "referral";
export type CriterionScore = { criterion: Criterion; score: number; evidence: string; tip: string };
export type CueResult = {
  cue_id: string;
  description: string;
  surfaced_turn: number | null;
  addressed: boolean;
  missed: boolean;
  note: string;
};
export type Evaluation = {
  summary: string;
  flagged: boolean;
  overall: number;
  warnings: string[];
  risk_cue_results: CueResult[];
  scores: CriterionScore[];
  created_at: string;
};
export type SessionStatus = "active" | "evaluated" | "eval_failed";
export type SessionSummary = {
  id: number;
  persona: Persona;
  language: Language;
  status: SessionStatus;
  started_at: string;
  ended_at: string | null;
};
export type SessionDetail = SessionSummary & {
  messages: ChatMessage[];
  evaluation: Evaluation | null;
  turns_left: number;
};
