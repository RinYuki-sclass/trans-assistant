import Database from "better-sqlite3";
import fs from "fs";
import path from "path";
import type {
  AiAnalysis,
  BeRiskLevel,
  CvTailorResult,
  InterviewPrepResult,
  JobRecord,
  JobStatus,
  RoleType,
  SyncLog,
  UserProfile,
  Verdict,
} from "@/types/job";

const DATA_DIR = path.join(process.cwd(), "data");
const DB_PATH = path.join(DATA_DIR, "jobs.db");

let dbInstance: Database.Database | null = null;

function ensureDb(): Database.Database {
  if (dbInstance) return dbInstance;

  if (!fs.existsSync(DATA_DIR)) {
    fs.mkdirSync(DATA_DIR, { recursive: true });
  }

  const db = new Database(DB_PATH);
  db.pragma("journal_mode = WAL");
  db.pragma("foreign_keys = ON");

  db.exec(`
    CREATE TABLE IF NOT EXISTS profile (
      id INTEGER PRIMARY KEY CHECK (id = 1),
      full_name TEXT NOT NULL DEFAULT 'Senior Web & Mobile Developer',
      headline TEXT NOT NULL DEFAULT '5 năm kinh nghiệm chuyên Web & Mobile (BE mức cơ bản)',
      years_experience INTEGER NOT NULL DEFAULT 5,
      summary_md TEXT NOT NULL,
      web_skills TEXT NOT NULL DEFAULT '[]',
      mobile_skills TEXT NOT NULL DEFAULT '[]',
      basic_be_skills TEXT NOT NULL DEFAULT '[]',
      include_keywords TEXT NOT NULL DEFAULT '[]',
      exclude_keywords TEXT NOT NULL DEFAULT '[]',
      target_salary TEXT NOT NULL DEFAULT 'Thỏa thuận / Theo năng lực Senior',
      preferred_work_mode TEXT NOT NULL DEFAULT 'Hybrid / Remote / Onsite linh hoạt',
      min_fit_score_alert INTEGER NOT NULL DEFAULT 75,
      rss_sources_enabled TEXT NOT NULL DEFAULT '["remoteok","remotive"]',
      updated_at TEXT NOT NULL DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS jobs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      jd_hash TEXT NOT NULL UNIQUE,
      url TEXT,
      source TEXT NOT NULL DEFAULT 'manual',
      title TEXT NOT NULL,
      company TEXT NOT NULL DEFAULT 'Chưa rõ công ty',
      salary TEXT,
      location TEXT,
      work_mode TEXT,
      raw_jd TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'inbox',
      fit_score INTEGER NOT NULL DEFAULT 0,
      be_risk TEXT NOT NULL DEFAULT 'unknown',
      role_type TEXT NOT NULL DEFAULT 'other',
      verdict TEXT NOT NULL DEFAULT 'CONSIDER',
      ai_analysis TEXT,
      cv_tailor TEXT,
      interview_prep TEXT,
      notes TEXT NOT NULL DEFAULT '',
      hr_contact TEXT,
      applied_at TEXT,
      follow_up_at TEXT,
      created_at TEXT NOT NULL DEFAULT (datetime('now')),
      updated_at TEXT NOT NULL DEFAULT (datetime('now'))
    );

    CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
    CREATE INDEX IF NOT EXISTS idx_jobs_fit_score ON jobs(fit_score DESC);
    CREATE INDEX IF NOT EXISTS idx_jobs_created_at ON jobs(created_at DESC);

    CREATE TABLE IF NOT EXISTS sync_logs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      source TEXT NOT NULL,
      fetched_count INTEGER NOT NULL DEFAULT 0,
      passed_filter_count INTEGER NOT NULL DEFAULT 0,
      saved_count INTEGER NOT NULL DEFAULT 0,
      skipped_duplicate_count INTEGER NOT NULL DEFAULT 0,
      error_message TEXT,
      created_at TEXT NOT NULL DEFAULT (datetime('now'))
    );
  `);

  const existingProfile = db
    .prepare("SELECT id FROM profile WHERE id = 1")
    .get();
  if (!existingProfile) {
    const defaultSummary = `## Kinh nghiệm 5 năm chuyên Web & Mobile
- Chuyên sâu xây dựng ứng dụng Web hiện đại (SPA/SSR, tối ưu hiệu năng, kiến trúc frontend, state management, responsive UI/UX).
- Có kinh nghiệm phát triển ứng dụng Mobile (cross-platform / hybrid, tích hợp API, push notification, tối ưu trải nghiệm người dùng, release App Store / Google Play).
- Backend nắm ở mức cơ bản: biết dùng Java (Spring Boot, Spring MVC), hiểu REST API / GraphQL, Auth (JWT/OAuth), tích hợp BaaS (Supabase/Firebase), làm việc được với SQL cơ bản.
- Không phù hợp với các vị trí thuần BE quá nặng (thiết kế hệ thống phân tán, Microservices quy mô lớn, Kubernetes/DevOps nặng, tối ưu JVM/DBA chuyên sâu hoặc thuần Go/.NET/PHP).`;

    db.prepare(
      `INSERT INTO profile (
        id, full_name, headline, years_experience, summary_md,
        web_skills, mobile_skills, basic_be_skills,
        include_keywords, exclude_keywords,
        target_salary, preferred_work_mode, min_fit_score_alert, rss_sources_enabled
      ) VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
    ).run(
      "Ứng viên Senior Web & Mobile",
      "Senior Frontend / Mobile Engineer (5 năm kinh nghiệm, biết Java Spring Boot/MVC cơ bản)",
      5,
      defaultSummary,
      JSON.stringify([
        "React",
        "Next.js",
        "TypeScript",
        "JavaScript",
        "Tailwind CSS",
        "HTML/CSS",
        "REST API",
      ]),
      JSON.stringify([
        "React Native",
        "Flutter",
        "Mobile UI/UX",
        "App Store / Play Store",
      ]),
      JSON.stringify([
        "Java",
        "Spring Boot",
        "Spring MVC",
        "REST API",
        "SQL cơ bản",
        "Firebase",
        "Supabase",
      ]),
      JSON.stringify([
        "frontend",
        "front-end",
        "web",
        "react",
        "next.js",
        "nextjs",
        "vue",
        "angular",
        "typescript",
        "mobile",
        "react native",
        "flutter",
        "ios",
        "android",
        "ui engineer",
        "spring boot",
        "spring mvc",
      ]),
      JSON.stringify([
        "intern",
        "fresher",
        "thực tập",
        ".net developer",
        "c# developer",
        "golang developer",
        "php developer",
        "sap",
        "embedded",
        "devops engineer",
        "sre",
        "data engineer",
        "qa engineer",
        "tester",
        "business analyst",
      ]),
      "Thỏa thuận (Level Senior 5 năm)",
      "TP. Hồ Chí Minh / Việt Nam (Onsite, Hybrid) hoặc Remote nhận ứng viên VN",
      75,
      JSON.stringify(["remoteok", "remotive"])
    );
  }

  dbInstance = db;
  return db;
}

function safeJsonParse<T>(value: string | null | undefined, fallback: T): T {
  if (!value) return fallback;
  try {
    return JSON.parse(value) as T;
  } catch {
    return fallback;
  }
}

interface RawProfileRow {
  id: number;
  full_name: string;
  headline: string;
  years_experience: number;
  summary_md: string;
  web_skills: string;
  mobile_skills: string;
  basic_be_skills: string;
  include_keywords: string;
  exclude_keywords: string;
  target_salary: string;
  preferred_work_mode: string;
  min_fit_score_alert: number;
  rss_sources_enabled: string;
  updated_at: string;
}

interface RawJobRow {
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
  ai_analysis: string | null;
  cv_tailor: string | null;
  interview_prep: string | null;
  notes: string;
  hr_contact: string | null;
  applied_at: string | null;
  follow_up_at: string | null;
  created_at: string;
  updated_at: string;
}

function mapJobRow(row: RawJobRow): JobRecord {
  return {
    ...row,
    ai_analysis: safeJsonParse<AiAnalysis | null>(row.ai_analysis, null),
    cv_tailor: safeJsonParse<CvTailorResult | null>(row.cv_tailor, null),
    interview_prep: safeJsonParse<InterviewPrepResult | null>(
      row.interview_prep,
      null
    ),
  };
}

export function getProfile(): UserProfile {
  const db = ensureDb();
  const row = db
    .prepare("SELECT * FROM profile WHERE id = 1")
    .get() as RawProfileRow;
  return {
    id: row.id,
    full_name: row.full_name,
    headline: row.headline,
    years_experience: row.years_experience,
    summary_md: row.summary_md,
    web_skills: safeJsonParse<string[]>(row.web_skills, []),
    mobile_skills: safeJsonParse<string[]>(row.mobile_skills, []),
    basic_be_skills: safeJsonParse<string[]>(row.basic_be_skills, []),
    include_keywords: safeJsonParse<string[]>(row.include_keywords, []),
    exclude_keywords: safeJsonParse<string[]>(row.exclude_keywords, []),
    target_salary: row.target_salary,
    preferred_work_mode: row.preferred_work_mode,
    min_fit_score_alert: row.min_fit_score_alert,
    rss_sources_enabled: safeJsonParse<string[]>(row.rss_sources_enabled, [
      "remoteok",
      "remotive",
    ]),
    updated_at: row.updated_at,
  };
}

export function updateProfile(
  patch: Partial<Omit<UserProfile, "id" | "updated_at">>
): UserProfile {
  const db = ensureDb();
  const current = getProfile();
  const merged = { ...current, ...patch };

  db.prepare(
    `UPDATE profile SET
      full_name = ?,
      headline = ?,
      years_experience = ?,
      summary_md = ?,
      web_skills = ?,
      mobile_skills = ?,
      basic_be_skills = ?,
      include_keywords = ?,
      exclude_keywords = ?,
      target_salary = ?,
      preferred_work_mode = ?,
      min_fit_score_alert = ?,
      rss_sources_enabled = ?,
      updated_at = datetime('now')
     WHERE id = 1`
  ).run(
    merged.full_name,
    merged.headline,
    merged.years_experience,
    merged.summary_md,
    JSON.stringify(merged.web_skills),
    JSON.stringify(merged.mobile_skills),
    JSON.stringify(merged.basic_be_skills),
    JSON.stringify(merged.include_keywords),
    JSON.stringify(merged.exclude_keywords),
    merged.target_salary,
    merged.preferred_work_mode,
    merged.min_fit_score_alert,
    JSON.stringify(merged.rss_sources_enabled)
  );

  return getProfile();
}

export function findJobByHash(jdHash: string): JobRecord | null {
  const db = ensureDb();
  const row = db
    .prepare("SELECT * FROM jobs WHERE jd_hash = ?")
    .get(jdHash) as RawJobRow | undefined;
  return row ? mapJobRow(row) : null;
}

export function getJobById(id: number): JobRecord | null {
  const db = ensureDb();
  const row = db
    .prepare("SELECT * FROM jobs WHERE id = ?")
    .get(id) as RawJobRow | undefined;
  return row ? mapJobRow(row) : null;
}

export interface ListJobsFilter {
  status?: string;
  minScore?: number;
  maxBeRisk?: BeRiskLevel;
  roleType?: RoleType;
  location?: string;
  search?: string;
}

export function listJobs(filter: ListJobsFilter = {}): JobRecord[] {
  const db = ensureDb();
  const conditions: string[] = [];
  const params: unknown[] = [];

  if (filter.status && filter.status !== "all") {
    if (filter.status === "kanban") {
      conditions.push(
        "status IN ('shortlist','applied','hr_screen','tech_interview','offer','rejected')"
      );
    } else {
      conditions.push("status = ?");
      params.push(filter.status);
    }
  }

  if (typeof filter.minScore === "number" && filter.minScore > 0) {
    conditions.push("fit_score >= ?");
    params.push(filter.minScore);
  }

  if (filter.maxBeRisk === "none") {
    conditions.push("be_risk = 'none'");
  } else if (filter.maxBeRisk === "basic") {
    conditions.push("be_risk IN ('none', 'basic')");
  } else if (filter.maxBeRisk === "moderate") {
    conditions.push("be_risk IN ('none', 'basic', 'moderate')");
  }

  if (filter.roleType) {
    conditions.push("role_type = ?");
    params.push(filter.roleType);
  }

  if (filter.location === "hcm") {
    conditions.push(
      "(LOWER(COALESCE(location,'')) LIKE '%hồ chí minh%' OR LOWER(COALESCE(location,'')) LIKE '%ho chi minh%' OR LOWER(COALESCE(location,'')) LIKE '%hcm%' OR LOWER(COALESCE(location,'')) LIKE '%hcmc%' OR LOWER(COALESCE(location,'')) LIKE '%saigon%' OR LOWER(COALESCE(location,'')) LIKE '%sài gòn%' OR LOWER(COALESCE(location,'')) LIKE '%tphcm%' OR LOWER(COALESCE(location,'')) LIKE '%tp.hcm%')"
    );
  } else if (filter.location === "vn") {
    conditions.push(
      "(LOWER(COALESCE(location,'')) LIKE '%vietnam%' OR LOWER(COALESCE(location,'')) LIKE '%việt nam%' OR LOWER(COALESCE(location,'')) LIKE '%vn%' OR LOWER(COALESCE(location,'')) LIKE '%hồ chí minh%' OR LOWER(COALESCE(location,'')) LIKE '%ho chi minh%' OR LOWER(COALESCE(location,'')) LIKE '%hcm%' OR LOWER(COALESCE(location,'')) LIKE '%hà nội%' OR LOWER(COALESCE(location,'')) LIKE '%hanoi%' OR LOWER(COALESCE(location,'')) LIKE '%đà nẵng%' OR LOWER(COALESCE(location,'')) LIKE '%da nang%' OR LOWER(COALESCE(location,'')) LIKE '%worldwide%' OR LOWER(COALESCE(location,'')) LIKE '%anywhere%')"
    );
  } else if (filter.location === "remote") {
    conditions.push(
      "(LOWER(COALESCE(work_mode,'')) LIKE '%remote%' OR LOWER(COALESCE(location,'')) LIKE '%remote%' OR LOWER(COALESCE(location,'')) LIKE '%worldwide%' OR LOWER(COALESCE(location,'')) LIKE '%anywhere%')"
    );
  }

  if (filter.search && filter.search.trim()) {
    const q = `%${filter.search.trim()}%`;
    conditions.push("(title LIKE ? OR company LIKE ? OR raw_jd LIKE ?)");
    params.push(q, q, q);
  }

  const where = conditions.length ? `WHERE ${conditions.join(" AND ")}` : "";
  const rows = db
    .prepare(
      `SELECT * FROM jobs ${where} ORDER BY fit_score DESC, created_at DESC LIMIT 300`
    )
    .all(...params) as RawJobRow[];

  return rows.map(mapJobRow);
}

export interface CreateJobInput {
  jd_hash: string;
  url?: string | null;
  source: string;
  title: string;
  company: string;
  salary?: string | null;
  location?: string | null;
  work_mode?: string | null;
  raw_jd: string;
  status?: JobStatus;
  fit_score?: number;
  be_risk?: BeRiskLevel;
  role_type?: RoleType;
  verdict?: Verdict;
  ai_analysis?: AiAnalysis | null;
}

export function createJob(input: CreateJobInput): JobRecord {
  const db = ensureDb();
  const stmt = db.prepare(`
    INSERT INTO jobs (
      jd_hash, url, source, title, company, salary, location, work_mode,
      raw_jd, status, fit_score, be_risk, role_type, verdict, ai_analysis
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);

  const info = stmt.run(
    input.jd_hash,
    input.url ?? null,
    input.source,
    input.title,
    input.company,
    input.salary ?? null,
    input.location ?? null,
    input.work_mode ?? null,
    input.raw_jd,
    input.status ?? "inbox",
    input.fit_score ?? 0,
    input.be_risk ?? "unknown",
    input.role_type ?? "other",
    input.verdict ?? "CONSIDER",
    input.ai_analysis ? JSON.stringify(input.ai_analysis) : null
  );

  return getJobById(Number(info.lastInsertRowid))!;
}

export function updateJob(
  id: number,
  patch: Partial<{
    title: string;
    company: string;
    salary: string | null;
    location: string | null;
    work_mode: string | null;
    url: string | null;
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
  }>
): JobRecord | null {
  const db = ensureDb();
  const existing = getJobById(id);
  if (!existing) return null;

  const sets: string[] = [];
  const params: unknown[] = [];

  const scalarFields = [
    "title",
    "company",
    "salary",
    "location",
    "work_mode",
    "url",
    "raw_jd",
    "status",
    "fit_score",
    "be_risk",
    "role_type",
    "verdict",
    "notes",
    "hr_contact",
    "applied_at",
    "follow_up_at",
  ] as const;

  for (const field of scalarFields) {
    if (field in patch) {
      sets.push(`${field} = ?`);
      params.push(patch[field] ?? null);
    }
  }

  if ("ai_analysis" in patch) {
    sets.push("ai_analysis = ?");
    params.push(patch.ai_analysis ? JSON.stringify(patch.ai_analysis) : null);
  }
  if ("cv_tailor" in patch) {
    sets.push("cv_tailor = ?");
    params.push(patch.cv_tailor ? JSON.stringify(patch.cv_tailor) : null);
  }
  if ("interview_prep" in patch) {
    sets.push("interview_prep = ?");
    params.push(
      patch.interview_prep ? JSON.stringify(patch.interview_prep) : null
    );
  }

  // Auto-set applied_at when moving to applied if empty
  if (patch.status === "applied" && !existing.applied_at && !patch.applied_at) {
    sets.push("applied_at = datetime('now')");
  }

  if (sets.length === 0) return existing;

  sets.push("updated_at = datetime('now')");
  params.push(id);

  db.prepare(`UPDATE jobs SET ${sets.join(", ")} WHERE id = ?`).run(...params);
  return getJobById(id);
}

export function deleteJob(id: number): boolean {
  const db = ensureDb();
  const info = db.prepare("DELETE FROM jobs WHERE id = ?").run(id);
  return info.changes > 0;
}

export function addSyncLog(log: Omit<SyncLog, "id" | "created_at">): SyncLog {
  const db = ensureDb();
  const info = db
    .prepare(
      `INSERT INTO sync_logs (
        source, fetched_count, passed_filter_count, saved_count, skipped_duplicate_count, error_message
      ) VALUES (?, ?, ?, ?, ?, ?)`
    )
    .run(
      log.source,
      log.fetched_count,
      log.passed_filter_count,
      log.saved_count,
      log.skipped_duplicate_count,
      log.error_message
    );
  return db
    .prepare("SELECT * FROM sync_logs WHERE id = ?")
    .get(Number(info.lastInsertRowid)) as SyncLog;
}

export function getRecentSyncLogs(limit = 10): SyncLog[] {
  const db = ensureDb();
  return db
    .prepare("SELECT * FROM sync_logs ORDER BY created_at DESC LIMIT ?")
    .all(limit) as SyncLog[];
}
