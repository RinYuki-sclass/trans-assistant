import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";
import { deleteJob, getJobById, updateJob } from "@/lib/db";

export const dynamic = "force-dynamic";

const patchJobSchema = z.object({
  title: z.string().min(1).optional(),
  company: z.string().min(1).optional(),
  salary: z.string().nullable().optional(),
  location: z.string().nullable().optional(),
  work_mode: z.string().nullable().optional(),
  url: z.string().nullable().optional(),
  raw_jd: z.string().optional(),
  status: z
    .enum([
      "inbox",
      "shortlist",
      "applied",
      "hr_screen",
      "tech_interview",
      "offer",
      "rejected",
      "archived",
    ])
    .optional(),
  notes: z.string().optional(),
  hr_contact: z.string().nullable().optional(),
  applied_at: z.string().nullable().optional(),
  follow_up_at: z.string().nullable().optional(),
});

export async function GET(
  _request: NextRequest,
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
  return NextResponse.json({ job });
}

export async function PATCH(
  request: NextRequest,
  context: { params: Promise<{ id: string }> }
) {
  const { id } = await context.params;
  const numId = Number(id);
  if (!Number.isInteger(numId)) {
    return NextResponse.json({ error: "ID không hợp lệ" }, { status: 400 });
  }

  try {
    const body = await request.json();
    const parsed = patchJobSchema.parse(body);
    const updated = updateJob(numId, parsed);
    if (!updated) {
      return NextResponse.json(
        { error: "Không tìm thấy job" },
        { status: 404 }
      );
    }
    return NextResponse.json({ job: updated });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Cập nhật thất bại" },
      { status: 400 }
    );
  }
}

export async function DELETE(
  _request: NextRequest,
  context: { params: Promise<{ id: string }> }
) {
  const { id } = await context.params;
  const numId = Number(id);
  if (!Number.isInteger(numId)) {
    return NextResponse.json({ error: "ID không hợp lệ" }, { status: 400 });
  }
  const ok = deleteJob(numId);
  if (!ok) {
    return NextResponse.json({ error: "Không tìm thấy job" }, { status: 404 });
  }
  return NextResponse.json({ deleted: true });
}
