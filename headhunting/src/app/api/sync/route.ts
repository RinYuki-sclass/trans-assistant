import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";
import { addSyncLog, getProfile } from "@/lib/db";
import { isGeminiConfigured } from "@/lib/gemini";
import { ingestCandidateJob, sleep } from "@/lib/ingest";
import {
  fetchGmailJobAlerts,
  isGmailConfigured,
  type RawCandidateJob,
} from "@/lib/sources/gmail";
import { fetchPublicFeeds } from "@/lib/sources/rss";

export const dynamic = "force-dynamic";

const syncRequestSchema = z.object({
  sources: z.array(z.enum(["gmail", "rss"])).default(["gmail", "rss"]),
  maxAiPerRun: z.number().int().min(1).max(20).default(8),
});

export async function POST(request: NextRequest) {
  try {
    const rawBody = await request.json().catch(() => ({}));
    const { sources, maxAiPerRun } = syncRequestSchema.parse(rawBody);
    const profile = getProfile();
    const useAi = isGeminiConfigured();

    const summary: Array<{
      source: string;
      fetched: number;
      passedFilter: number;
      saved: number;
      duplicates: number;
      error: string | null;
    }> = [];

    let aiCallsUsed = 0;

    async function processBatch(sourceName: string, items: RawCandidateJob[]) {
      let passedFilter = 0;
      let saved = 0;
      let duplicates = 0;
      let errorMsg: string | null = null;

      for (const item of items) {
        if (useAi && aiCallsUsed >= maxAiPerRun) {
          break;
        }
        try {
          const res = await ingestCandidateJob(item, {
            skipHardFilter: false,
            useAi,
          });

          if (res.status === "duplicate") {
            duplicates++;
          } else if (res.status === "saved") {
            passedFilter++;
            saved++;
            if (useAi) {
              aiCallsUsed++;
              // Delay nhẹ giữa các lần gọi để tôn trọng RPM của Google AI Studio Free Tier
              await sleep(2200);
            }
          }
        } catch (err) {
          errorMsg = err instanceof Error ? err.message : String(err);
          // Dừng sớm nếu dính rate limit 429
          if (errorMsg.includes("429") || errorMsg.includes("RESOURCE_EXHAUSTED")) {
            break;
          }
        }
      }

      addSyncLog({
        source: sourceName,
        fetched_count: items.length,
        passed_filter_count: passedFilter,
        saved_count: saved,
        skipped_duplicate_count: duplicates,
        error_message: errorMsg,
      });

      summary.push({
        source: sourceName,
        fetched: items.length,
        passedFilter,
        saved,
        duplicates,
        error: errorMsg,
      });
    }

    if (sources.includes("gmail")) {
      if (!isGmailConfigured()) {
        summary.push({
          source: "gmail",
          fetched: 0,
          passedFilter: 0,
          saved: 0,
          duplicates: 0,
          error: "Chưa cấu hình GMAIL_USER / GMAIL_APP_PASSWORD trong .env.local",
        });
      } else {
        try {
          const gmailItems = await fetchGmailJobAlerts(15);
          await processBatch("gmail", gmailItems);
        } catch (err) {
          const msg = err instanceof Error ? err.message : String(err);
          addSyncLog({
            source: "gmail",
            fetched_count: 0,
            passed_filter_count: 0,
            saved_count: 0,
            skipped_duplicate_count: 0,
            error_message: msg,
          });
          summary.push({
            source: "gmail",
            fetched: 0,
            passedFilter: 0,
            saved: 0,
            duplicates: 0,
            error: msg,
          });
        }
      }
    }

    if (sources.includes("rss")) {
      const { jobs: rssItems, errors } = await fetchPublicFeeds(
        profile.rss_sources_enabled
      );
      await processBatch("rss", rssItems);
      if (errors.length > 0 && summary.length > 0) {
        const last = summary[summary.length - 1];
        last.error = [last.error, ...errors].filter(Boolean).join(" | ");
      }
    }

    return NextResponse.json({
      ok: true,
      geminiEnabled: useAi,
      aiCallsUsed,
      summary,
    });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Đồng bộ thất bại" },
      { status: 500 }
    );
  }
}
