import { NextResponse } from "next/server";
import { getRecentSyncLogs, listJobs } from "@/lib/db";
import { isGeminiConfigured } from "@/lib/gemini";
import { isGmailConfigured } from "@/lib/sources/gmail";
import { isTelegramConfigured } from "@/lib/telegram";

export const dynamic = "force-dynamic";

export async function GET() {
  const allJobs = listJobs({ status: "all" });
  const counts = {
    inbox: allJobs.filter((j) => j.status === "inbox").length,
    shortlist: allJobs.filter((j) => j.status === "shortlist").length,
    applied: allJobs.filter((j) => j.status === "applied").length,
    interview: allJobs.filter(
      (j) => j.status === "hr_screen" || j.status === "tech_interview"
    ).length,
    offer: allJobs.filter((j) => j.status === "offer").length,
    archived: allJobs.filter((j) => j.status === "archived").length,
    total: allJobs.length,
  };

  return NextResponse.json({
    config: {
      geminiConfigured: isGeminiConfigured(),
      gmailConfigured: isGmailConfigured(),
      telegramConfigured: isTelegramConfigured(),
      gmailLabel: process.env.GMAIL_LABEL || "JobAlerts",
      fastModel: process.env.GEMINI_FAST_MODEL || "gemini-2.5-flash-lite",
      deepModel: process.env.GEMINI_DEEP_MODEL || "gemini-2.5-flash",
    },
    counts,
    recentSyncLogs: getRecentSyncLogs(8),
  });
}
