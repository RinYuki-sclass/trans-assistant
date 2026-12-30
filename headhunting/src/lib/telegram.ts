import type { JobRecord } from "@/types/job";

export function isTelegramConfigured(): boolean {
  return Boolean(
    process.env.TELEGRAM_BOT_TOKEN?.trim() &&
      process.env.TELEGRAM_CHAT_ID?.trim()
  );
}

export async function notifyTelegramHighFitJob(job: JobRecord): Promise<void> {
  if (!isTelegramConfigured()) return;

  const token = process.env.TELEGRAM_BOT_TOKEN!.trim();
  const chatId = process.env.TELEGRAM_CHAT_ID!.trim();

  const summary =
    job.ai_analysis?.summary_3_lines?.map((s) => `• ${s}`).join("\n") ||
    job.ai_analysis?.short_reason ||
    "";

  const text = [
    `🎯 *Job Fit ${job.fit_score}/100* | BE: \`${job.be_risk}\``,
    `*${job.title}* — ${job.company}`,
    job.salary ? `💰 ${job.salary}` : null,
    summary ? `\n${summary}` : null,
    job.url ? `\n🔗 ${job.url}` : null,
    `\n📌 Mở local: http://localhost:3000/jobs/${job.id}`,
  ]
    .filter(Boolean)
    .join("\n");

  try {
    await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        chat_id: chatId,
        text,
        parse_mode: "Markdown",
        disable_web_page_preview: true,
      }),
    });
  } catch {
    // Không làm gián đoạn luồng đồng bộ nếu Telegram lỗi mạng
  }
}
