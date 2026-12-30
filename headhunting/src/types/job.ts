export type JobStatus =
  | "inbox"
  | "shortlist"
  | "applied"
  | "hr_screen"
  | "tech_interview"
  | "offer"
  | "rejected"
  | "archived";

export type BeRiskLevel = "none" | "basic" | "moderate" | "heavy" | "unknown";

export type RoleType = "web" | "mobile" | "web_mobile" | "fullstack" | "other";

export type Verdict = "APPLY_NOW" | "CONSIDER" | "SKIP";

export interface MissingSkill {
  skill: string;
  learnable_quickly: boolean;
  note?: string;
}

export interface AiAnalysis {
  fit_score: number;
  be_risk: BeRiskLevel;
  role_type: RoleType;
  verdict: Verdict;
  scores: {
    web_match: number;
    mobile_match: number;
    be_pressure: number;
  };
  summary_3_lines: string[];
  green_flags: string[];
  red_flags: string[];
  matched_skills: string[];
  missing_skills: MissingSkill[];
  short_reason: string;
}

export interface CvTailorResult {
  headline_suggestion: string;
  priority_projects: string[];
  bullet_points: string[];
  keywords_to_add: string[];
  hr_message: string;
  generated_at: string;
}

export interface InterviewQuestion {
  question: string;
  why_asked: string;
  key_points: string[];
}

export interface InterviewPrepResult {
  web_mobile_questions: InterviewQuestion[];
  be_defense_questions: InterviewQuestion[];
  questions_to_ask_interviewer: string[];
  generated_at: string;
}

export interface JobRecord {
  id: number;
  jd_hash: string;
  url: string | null;
  source: string;
  title: string;
  company: string;
  salary: string | null;
  location: string | null;
  work_mode: string | null;
  raw_jd: string;
  status: JobStatus;
  fit_score: number;
  be_risk: BeRiskLevel;
  role_type: RoleType;
  verdict: Verdict;
  ai_analysis: AiAnalysis | null;
  cv_tailor: CvTailorResult | null;
  interview_prep: InterviewPrepResult | null;
  notes: string;
  hr_contact: string | null;
  applied_at: string | null;
  follow_up_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface UserProfile {
  id: number;
  full_name: string;
  headline: string;
  years_experience: number;
  summary_md: string;
  web_skills: string[];
  mobile_skills: string[];
  basic_be_skills: string[];
  include_keywords: string[];
  exclude_keywords: string[];
  target_salary: string;
  preferred_work_mode: string;
  min_fit_score_alert: number;
  rss_sources_enabled: string[];
  updated_at: string;
}

export interface SyncLog {
  id: number;
  source: string;
  fetched_count: number;
  passed_filter_count: number;
  saved_count: number;
  skipped_duplicate_count: number;
  error_message: string | null;
  created_at: string;
}
