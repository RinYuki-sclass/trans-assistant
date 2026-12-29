import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";
import { listJobs } from "@/lib/db";
import { ingestCandidateJob } from "@/lib/ingest";
import type { BeRiskLevel, RoleType } from "@/types/job";

export const dynamic = "force-dynamic";

const createManualJobSchema = z.object({
  raw_jd: z.string().min(20, "Nội dung JD quá ngắn (tối thiểu 20 ký tự)"),
  url: z.string().optional().nullable(),
  title: z.string().optional(),
  company: z.string().optional(),
  use_ai: z.boolean().optional(),
});

export async function GET(request: NextRequest) {
  const sp = request.nextUrl.searchParams;
  const status = sp.get("status") || "all";
  const minScoreRaw = sp.get("minScore");
  const minScore = minScoreRaw ? Number(minScoreRaw) : undefined;
  const maxBeRisk = (sp.get("maxBeRisk") || undefined) as
    | BeRiskLevel
    | undefined;
  const roleType = (sp.get("roleType") || undefined) as RoleType | undefined;
  const location = sp.get("location") || undefined;
  const search = sp.get("search") || undefined;

  const jobs = listJobs({
    status,
    minScore,
    maxBeRisk,
    roleType,
    location,
    search,
  });
  return NextResponse.json({ jobs });
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const parsed = createManualJobSchema.parse(body);

    const firstLine =
      parsed.raw_jd
        .split("\n")
        .map((l) => l.trim())
        .find((l) => l.length > 3) || "JD mới dán thủ công";

    const result = await ingestCandidateJob(
      {
        source: "manual",
        title: parsed.title?.trim() || firstLine.slice(0, 120),
        company: parsed.company?.trim() || "Đang trích xuất...",
        url: parsed.url?.trim() || null,
        rawText: parsed.raw_jd,
      },
      {
        skipHardFilter: true,
        useAi: parsed.use_ai !== false,
      }
    );

    if (result.status === "duplicate") {
      return NextResponse.json(
        {
          duplicate: true,
          job: result.job,
          message: "JD này đã tồn tại trong cơ sở dữ liệu.",
        },
        { status: 200 }
      );
    }

    return NextResponse.json(
      { duplicate: false, job: result.job },
      { status: 201 }
    );
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Không thể thêm JD" },
      { status: 400 }
    );
  }
}
