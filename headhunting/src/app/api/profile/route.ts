import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";
import { getProfile, updateProfile } from "@/lib/db";

export const dynamic = "force-dynamic";

const profilePatchSchema = z.object({
  full_name: z.string().min(1).optional(),
  headline: z.string().min(1).optional(),
  years_experience: z.number().int().min(0).max(50).optional(),
  summary_md: z.string().optional(),
  web_skills: z.array(z.string()).optional(),
  mobile_skills: z.array(z.string()).optional(),
  basic_be_skills: z.array(z.string()).optional(),
  include_keywords: z.array(z.string()).optional(),
  exclude_keywords: z.array(z.string()).optional(),
  target_salary: z.string().optional(),
  preferred_work_mode: z.string().optional(),
  min_fit_score_alert: z.number().int().min(0).max(100).optional(),
  rss_sources_enabled: z.array(z.string()).optional(),
});

export async function GET() {
  return NextResponse.json(getProfile());
}

export async function PUT(request: NextRequest) {
  try {
    const body = await request.json();
    const parsed = profilePatchSchema.parse(body);
    const updated = updateProfile(parsed);
    return NextResponse.json(updated);
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Dữ liệu không hợp lệ" },
      { status: 400 }
    );
  }
}
