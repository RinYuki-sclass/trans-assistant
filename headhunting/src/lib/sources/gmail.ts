import { ImapFlow } from "imapflow";
import { simpleParser } from "mailparser";

export interface RawCandidateJob {
  source: string;
  title: string;
  company: string;
  url: string | null;
  salary?: string | null;
  location?: string | null;
  rawText: string;
}

export function isGmailConfigured(): boolean {
  const user = process.env.GMAIL_USER?.trim();
  const pass = process.env.GMAIL_APP_PASSWORD?.trim();
  return Boolean(
    user &&
      pass &&
      user !== "your_email@gmail.com" &&
      pass !== "xxxx_xxxx_xxxx_xxxx"
  );
}

function extractFirstJobUrl(text: string, html?: string): string | null {
  const combined = `${html || ""}\n${text}`;
  const urlMatches = combined.match(/https?:\/\/[^\s"'<>)\]]+/gi) || [];
  const preferred = urlMatches.find((u) =>
    /(itviec|linkedin\.com\/.*jobs|topcv|topdev|indeed|wellfound|vietnamworks|careerviet|glints|jobs)/i.test(
      u
    )
  );
  return preferred || urlMatches[0] || null;
}

function guessSourceFromSender(from: string): string {
  const lower = from.toLowerCase();
  if (lower.includes("linkedin")) return "gmail:linkedin";
  if (lower.includes("itviec")) return "gmail:itviec";
  if (lower.includes("topdev")) return "gmail:topdev";
  if (lower.includes("topcv")) return "gmail:topcv";
  if (lower.includes("indeed")) return "gmail:indeed";
  if (lower.includes("wellfound")) return "gmail:wellfound";
  return "gmail";
}

export async function fetchGmailJobAlerts(
  maxEmails = 15
): Promise<RawCandidateJob[]> {
  if (!isGmailConfigured()) {
    throw new Error(
      "Chưa cấu hình GMAIL_USER và GMAIL_APP_PASSWORD trong .env.local."
    );
  }

  const label = process.env.GMAIL_LABEL?.trim() || "JobAlerts";
  const client = new ImapFlow({
    host: "imap.gmail.com",
    port: 993,
    secure: true,
    auth: {
      user: process.env.GMAIL_USER!.trim(),
      pass: process.env.GMAIL_APP_PASSWORD!.trim().replace(/\s+/g, ""),
    },
    logger: false,
  });

  const results: RawCandidateJob[] = [];

  await client.connect();
  try {
    const lock = await client.getMailboxLock(label);
    try {
      const uids = await client.search({ seen: false }, { uid: true });
      const targetUids = (uids || []).slice(-maxEmails);

      for (const uid of targetUids) {
        const msg = await client.fetchOne(
          String(uid),
          { source: true },
          { uid: true }
        );
        if (!msg || !msg.source) continue;

        const parsed = await simpleParser(msg.source);
        const subject = parsed.subject?.trim() || "Email Job Alert";
        const fromText = parsed.from?.text || "";
        const bodyText =
          parsed.text?.trim() ||
          (typeof parsed.html === "string"
            ? parsed.html.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim()
            : "");

        if (!bodyText || bodyText.length < 40) continue;

        const url = extractFirstJobUrl(
          bodyText,
          typeof parsed.html === "string" ? parsed.html : undefined
        );

        results.push({
          source: guessSourceFromSender(fromText),
          title: subject,
          company: fromText.split("<")[0]?.trim() || "Email Alert",
          url,
          rawText: `Subject: ${subject}\nFrom: ${fromText}\n\n${bodyText.slice(0, 8000)}`,
        });

        // Đánh dấu đã đọc để lần đồng bộ sau không kéo lại
        await client.messageFlagsAdd(String(uid), ["\\Seen"], { uid: true });
      }
    } finally {
      lock.release();
    }
  } finally {
    await client.logout();
  }

  return results;
}
