import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";
import { getJobById, getProfile, updateJob } from "@/lib/db";
import {
  analyzeJdWithGemini,
  generateCvTailorWithGemini,
  generateInterviewPrepWithGemini,
} from "@/lib/gemini";

export const dynamic = "force-dynamic";

const aiActionSchema = z.object({
  action: z.enum(["reanalyze", "cv_tailor", "interview_prep"]),
});

export async function POST(
  request: NextRequest,
  context: { params: Promise<{ id: string }> }
) {
  const { id } = await context.params;
  const numId = Number(id);
  if (!Number.isInteger(numId)) {
    return NextResponse.json({ error: "ID không hợp lệ" }, { status: 400 });
  }

  const job = getJobById(numId);
  if (!job) {
    return NextResponse.json({ error: "Không tìm thấy job" }, { status: 404 });
  }

  try {
    const body = await request.json();
    const { action } = aiActionSchema.parse(body);
    const profile = getProfile();

    if (action === "reanalyze") {
      const result = await analyzeJdWithGemini(job.raw_jd, profile, {
        title: job.title,
        company: job.company,
        url: job.url,
      });
      const updated = updateJob(numId, {
        title: result.job_info.title,
        company: result.job_info.company,
        salary: result.job_info.salary || job.salary,
        location: result.job_info.location || job.location,
        work_mode: result.job_info.work_mode || job.work_mode,
        fit_score: result.analysis.fit_score,
        be_risk: result.analysis.be_risk,
        role_type: result.analysis.role_type,
        verdict: result.analysis.verdict,
        ai_analysis: result.analysis,
      });
      return NextResponse.json({ job: updated });
    }

    if (action === "cv_tailor") {
      const cvTailor = await generateCvTailorWithGemini(job, profile);
      const updated = updateJob(numId, { cv_tailor: cvTailor });
      return NextResponse.json({ job: updated });
    }

    const interviewPrep = await generateInterviewPrepWithGemini(job, profile);
    const updated = updateJob(numId, { interview_prep: interviewPrep });
    return NextResponse.json({ job: updated });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Lỗi gọi Gemini AI" },
      { status: 500 }
    );
  }
}
