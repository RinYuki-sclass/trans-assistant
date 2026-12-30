import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import type { BeRiskLevel, JobStatus, RoleType } from "@/types/job";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export const JOB_STATUS_META: Record<
  JobStatus,
  { label: string; color: string; kanbanVisible: boolean }
> = {
  inbox: {
    label: "Inbox mới",
    color: "bg-slate-100 text-slate-700 border-slate-200",
    kanbanVisible: false,
  },
  shortlist: {
    label: "Chờ Apply",
    color: "bg-blue-50 text-blue-700 border-blue-200",
    kanbanVisible: true,
  },
  applied: {
    label: "Đã nộp",
    color: "bg-indigo-50 text-indigo-700 border-indigo-200",
    kanbanVisible: true,
  },
  hr_screen: {
    label: "HR Screen",
    color: "bg-amber-50 text-amber-700 border-amber-200",
    kanbanVisible: true,
  },
  tech_interview: {
    label: "Phỏng vấn Tech",
    color: "bg-purple-50 text-purple-700 border-purple-200",
    kanbanVisible: true,
  },
  offer: {
    label: "Offer",
    color: "bg-emerald-50 text-emerald-700 border-emerald-200",
    kanbanVisible: true,
  },
  rejected: {
    label: "Fail / Từ chối",
    color: "bg-rose-50 text-rose-700 border-rose-200",
    kanbanVisible: true,
  },
  archived: {
    label: "Đã ẩn",
    color: "bg-zinc-100 text-zinc-500 border-zinc-200",
    kanbanVisible: false,
  },
};

export const BE_RISK_META: Record<
  BeRiskLevel,
  { label: string; badgeClass: string; rank: number }
> = {
  none: {
    label: "BE: Không cần",
    badgeClass: "bg-emerald-50 text-emerald-700 border-emerald-200",
    rank: 0,
  },
  basic: {
    label: "BE: Cơ bản",
    badgeClass: "bg-sky-50 text-sky-700 border-sky-200",
    rank: 1,
  },
  moderate: {
    label: "BE: Trung bình",
    badgeClass: "bg-amber-50 text-amber-700 border-amber-200",
    rank: 2,
  },
  heavy: {
    label: "BE: Nặng (Né)",
    badgeClass: "bg-rose-50 text-rose-700 border-rose-200",
    rank: 3,
  },
  unknown: {
    label: "BE: Chưa rõ",
    badgeClass: "bg-slate-100 text-slate-600 border-slate-200",
    rank: 2,
  },
};

export const ROLE_TYPE_META: Record<RoleType, string> = {
  web: "Web / Frontend",
  mobile: "Mobile",
  web_mobile: "Web + Mobile",
  fullstack: "Fullstack",
  other: "Khác",
};

export function daysSince(isoDate: string | null): number | null {
  if (!isoDate) return null;
  const parsed = new Date(isoDate).getTime();
  if (Number.isNaN(parsed)) return null;
  return Math.floor((Date.now() - parsed) / (1000 * 60 * 60 * 24));
}

export function formatShortDate(isoDate: string | null): string {
  if (!isoDate) return "—";
  const d = new Date(isoDate);
  if (Number.isNaN(d.getTime())) return "—";
  return d.toLocaleDateString("vi-VN", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
  });
}
