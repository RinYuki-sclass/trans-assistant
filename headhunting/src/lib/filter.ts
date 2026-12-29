import crypto from "crypto";
import type { UserProfile } from "@/types/job";

export function computeJdHash(input: {
  url?: string | null;
  title?: string;
  company?: string;
  rawText: string;
}): string {
  const normalizedUrl = input.url?.trim().toLowerCase().replace(/\/+$/, "");
  const seed = normalizedUrl
    ? `url:${normalizedUrl}`
    : `text:${(input.title || "").trim().toLowerCase()}|${(input.company || "").trim().toLowerCase()}|${input.rawText
        .replace(/\s+/g, " ")
        .trim()
        .slice(0, 600)
        .toLowerCase()}`;

  return crypto.createHash("sha256").update(seed).digest("hex").slice(0, 32);
}

export interface HardFilterResult {
  passed: boolean;
  reason?: string;
}

/**
 * Tầng 1: Lọc thô 0-token bằng keyword từ UserProfile để tránh tốn quota Gemini cho job sai lệch rõ ràng.
 */
export function runHardFilter(
  title: string,
  text: string,
  profile: UserProfile
): HardFilterResult {
  const titleLower = title.toLowerCase();
  const combined = `${title} ${text}`.toLowerCase();

  const hasInclude =
    profile.include_keywords.length === 0 ||
    profile.include_keywords.some((kw) => {
      const k = kw.trim().toLowerCase();
      return k.length > 0 && combined.includes(k);
    });

  if (!hasInclude) {
    return {
      passed: false,
      reason: "Không chứa từ khóa Web/Mobile mục tiêu",
    };
  }

  // Exclude only if matched in title AND title does NOT contain a strong web/mobile keyword
  const strongWebMobileInTitle = [
    "frontend",
    "front-end",
    "react",
    "next",
    "vue",
    "angular",
    "mobile",
    "flutter",
    "ios",
    "android",
    "ui ",
  ].some((k) => titleLower.includes(k));

  for (const ex of profile.exclude_keywords) {
    const k = ex.trim().toLowerCase();
    if (!k) continue;
    if (titleLower.includes(k) && !strongWebMobileInTitle) {
      return {
        passed: false,
        reason: `Bị loại bởi từ khóa né trong tiêu đề: "${ex}"`,
      };
    }
  }

  return { passed: true };
}
