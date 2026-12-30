import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";
import { ingestCandidateJob } from "@/lib/ingest";

export const dynamic = "force-dynamic";

const corsHeaders = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
};

const clipSchema = z.object({
  url: z.string().url().optional(),
  title: z.string().optional(),
  text: z.string().min(20),
});

export async function OPTIONS() {
  return new NextResponse(null, { status: 204, headers: corsHeaders });
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const parsed = clipSchema.parse(body);

    const result = await ingestCandidateJob(
      {
        source: "extension",
        title: parsed.title?.trim() || "Clipped Job",
        company: "Đang trích xuất...",
        url: parsed.url || null,
        rawText: parsed.text,
      },
      { skipHardFilter: true, useAi: true }
    );

    return NextResponse.json(
      {
        status: result.status,
        job_id: result.job?.id,
        fit_score: result.job?.fit_score,
        be_risk: result.job?.be_risk,
        title: result.job?.title,
      },
      { status: result.status === "duplicate" ? 200 : 201, headers: corsHeaders }
    );
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Clip thất bại" },
      { status: 400, headers: corsHeaders }
    );
  }
}
