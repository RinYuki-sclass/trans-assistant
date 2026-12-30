import { createJob, findJobByHash, getProfile } from "@/lib/db";
import { computeJdHash, runHardFilter } from "@/lib/filter";
import { analyzeJdWithGemini, isGeminiConfigured } from "@/lib/gemini";
import type { RawCandidateJob } from "@/lib/sources/gmail";
import { notifyTelegramHighFitJob } from "@/lib/telegram";
import type { JobRecord } from "@/types/job";

export interface IngestOptions {
  skipHardFilter?: boolean;
  useAi?: boolean;
}

export interface IngestSingleResult {
  status: "saved" | "duplicate" | "filtered_out";
  job?: JobRecord;
  reason?: string;
}

export async function ingestCandidateJob(
  candidate: RawCandidateJob,
  options: IngestOptions = {}
): Promise<IngestSingleResult> {
  const profile = getProfile();
  const jdHash = computeJdHash({
    url: candidate.url,
    title: candidate.title,
    company: candidate.company,
    rawText: candidate.rawText,
  });

  const existing = findJobByHash(jdHash);
  if (existing) {
    return { status: "duplicate", job: existing };
  }

  if (!options.skipHardFilter) {
    const hardCheck = runHardFilter(
      candidate.title,
      candidate.rawText,
      profile
    );
    if (!hardCheck.passed) {
      return { status: "filtered_out", reason: hardCheck.reason };
    }
  }

  const shouldUseAi = options.useAi !== false && isGeminiConfigured();

  let title = candidate.title;
  let company = candidate.company;
  let salary = candidate.salary ?? null;
  let location = candidate.location ?? null;
  let workMode: string | null = null;
  let fitScore = 50;
  let beRisk: JobRecord["be_risk"] = "unknown";
  let roleType: JobRecord["role_type"] = "other";
  let verdict: JobRecord["verdict"] = "CONSIDER";
  let aiAnalysis: JobRecord["ai_analysis"] = null;

  if (shouldUseAi) {
    const analyzed = await analyzeJdWithGemini(candidate.rawText, profile, {
      title: candidate.title,
      company: candidate.company,
      url: candidate.url,
    });
    title = analyzed.job_info.title;
    company = analyzed.job_info.company;
    salary = analyzed.job_info.salary || salary;
    location = analyzed.job_info.location || location;
    workMode = analyzed.job_info.work_mode || null;
    fitScore = analyzed.analysis.fit_score;
    beRisk = analyzed.analysis.be_risk;
    roleType = analyzed.analysis.role_type;
    verdict = analyzed.analysis.verdict;
    aiAnalysis = analyzed.analysis;
  }

  const autoArchive =
    shouldUseAi && (verdict === "SKIP" || beRisk === "heavy" || fitScore < 45);

  const saved = createJob({
    jd_hash: jdHash,
    url: candidate.url,
    source: candidate.source,
    title,
    company,
    salary,
    location,
    work_mode: workMode,
    raw_jd: candidate.rawText,
    status: autoArchive ? "archived" : "inbox",
    fit_score: fitScore,
    be_risk: beRisk,
    role_type: roleType,
    verdict,
    ai_analysis: aiAnalysis,
  });

  if (
    !autoArchive &&
    saved.fit_score >= profile.min_fit_score_alert &&
    (saved.be_risk === "none" || saved.be_risk === "basic")
  ) {
    await notifyTelegramHighFitJob(saved);
  }

  return { status: "saved", job: saved };
}

export function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}
