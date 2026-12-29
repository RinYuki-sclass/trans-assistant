"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import {
  RefreshCw,
  Plus,
  Check,
  Archive,
  ExternalLink,
  Search,
  AlertTriangle,
  Sparkles,
  Loader2,
  Keyboard,
} from "lucide-react";
import { PasteJdModal } from "@/components/PasteJdModal";
import { BE_RISK_META, cn, formatShortDate, ROLE_TYPE_META } from "@/lib/utils";
import type { BeRiskLevel, JobRecord, RoleType } from "@/types/job";

interface SyncSummaryItem {
  source: string;
  fetched: number;
  passedFilter: number;
  saved: number;
  duplicates: number;
  error: string | null;
}

export default function InboxPage() {
  const router = useRouter();
  const [jobs, setJobs] = useState<JobRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [syncMessage, setSyncMessage] = useState<string | null>(null);
  const [pasteOpen, setPasteOpen] = useState(false);

  // Filters
  const [tab, setTab] = useState<"inbox" | "archived" | "all">("inbox");
  const [minScore, setMinScore] = useState<number>(0);
  const [maxBeRisk, setMaxBeRisk] = useState<BeRiskLevel | "">("");
  const [roleType, setRoleType] = useState<RoleType | "">("");
  const [locationFilter, setLocationFilter] = useState<string>("");
  const [search, setSearch] = useState("");
  const [selectedIndex, setSelectedIndex] = useState(0);

  const loadJobs = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({ status: tab });
      if (minScore > 0) params.set("minScore", String(minScore));
      if (maxBeRisk) params.set("maxBeRisk", maxBeRisk);
      if (roleType) params.set("roleType", roleType);
      if (locationFilter) params.set("location", locationFilter);
      if (search.trim()) params.set("search", search.trim());

      const res = await fetch(`/api/jobs?${params.toString()}`);
      const data = await res.json();
      setJobs(data.jobs || []);
      setSelectedIndex(0);
    } finally {
      setLoading(false);
    }
  }, [tab, minScore, maxBeRisk, roleType, locationFilter, search]);

  useEffect(() => {
    loadJobs();
  }, [loadJobs]);

  const moveJob = useCallback(
    async (jobId: number, status: "shortlist" | "archived" | "inbox") => {
      setJobs((prev) =>
        tab === "all"
          ? prev.map((j) => (j.id === jobId ? { ...j, status } : j))
          : prev.filter((j) => j.id !== jobId)
      );
      await fetch(`/api/jobs/${jobId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status }),
      });
    },
    [tab]
  );

  // Keyboard triage: J/K di chuyển, A đưa vào Chờ Apply, X Ẩn, Enter mở chi tiết
  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (pasteOpen) return;
      const target = e.target as HTMLElement | null;
      if (
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.tagName === "SELECT")
      ) {
        return;
      }
      if (jobs.length === 0) return;

      const current = jobs[Math.min(selectedIndex, jobs.length - 1)];
      if (e.key === "j" || e.key === "ArrowDown") {
        e.preventDefault();
        setSelectedIndex((i) => Math.min(jobs.length - 1, i + 1));
      } else if (e.key === "k" || e.key === "ArrowUp") {
        e.preventDefault();
        setSelectedIndex((i) => Math.max(0, i - 1));
      } else if (e.key.toLowerCase() === "a" && current) {
        e.preventDefault();
        moveJob(current.id, "shortlist");
      } else if (e.key.toLowerCase() === "x" && current) {
        e.preventDefault();
        moveJob(current.id, "archived");
      } else if (e.key === "Enter" && current) {
        e.preventDefault();
        router.push(`/jobs/${current.id}`);
      }
    }

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [jobs, selectedIndex, pasteOpen, moveJob, router]);

  async function handleSync(sources: Array<"gmail" | "rss">) {
    setSyncing(true);
    setSyncMessage(null);
    try {
      const res = await fetch("/api/sync", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sources, maxAiPerRun: 8 }),
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || "Lỗi đồng bộ");
      }
      const items = (data.summary || []) as SyncSummaryItem[];
      const msg = items
        .map((s) =>
          s.error
            ? `${s.source.toUpperCase()}: ${s.error}`
            : `${s.source.toUpperCase()}: kéo ${s.fetched}, lưu mới ${s.saved}, trùng ${s.duplicates}`
        )
        .join(" | ");
      setSyncMessage(msg || "Đồng bộ xong.");
      await loadJobs();
    } catch (err) {
      setSyncMessage(
        err instanceof Error ? err.message : "Đồng bộ gặp lỗi không xác định"
      );
    } finally {
      setSyncing(false);
    }
  }

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Inbox Sàng lọc Job
          </h1>
          <p className="text-sm text-slate-500">
            Tự động kéo từ Gmail JobAlerts + RSS, lọc bởi Gemini theo profile 5
            năm Web &amp; Mobile.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => handleSync(["gmail", "rss"])}
            disabled={syncing}
            className="px-3.5 py-2 rounded-lg text-sm font-medium bg-white border border-slate-200 hover:bg-slate-50 text-slate-800 flex items-center gap-2 disabled:opacity-60"
          >
            {syncing ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <RefreshCw className="w-4 h-4" />
            )}
            {syncing ? "Đang kéo & lọc AI..." : "Đồng bộ Gmail + RSS"}
          </button>

          <button
            onClick={() => setPasteOpen(true)}
            className="px-3.5 py-2 rounded-lg text-sm font-medium bg-slate-900 hover:bg-slate-800 text-white flex items-center gap-2"
          >
            <Plus className="w-4 h-4" />
            Dán JD nhanh
          </button>
        </div>
      </div>

      {syncMessage && (
        <div className="rounded-lg border border-sky-200 bg-sky-50 px-4 py-2.5 text-sm text-sky-900 flex items-center justify-between">
          <span>{syncMessage}</span>
          <button
            onClick={() => setSyncMessage(null)}
            className="text-xs font-medium text-sky-700 hover:underline ml-4"
          >
            Đóng
          </button>
        </div>
      )}

      {/* Filter Bar */}
      <div className="bg-white rounded-xl border border-slate-200 p-3.5 flex flex-wrap items-center gap-3">
        <div className="flex rounded-lg bg-slate-100 p-1 text-xs font-medium">
          {(
            [
              ["inbox", "Inbox mới"],
              ["archived", "Đã ẩn / BE nặng"],
              ["all", "Tất cả"],
            ] as const
          ).map(([key, label]) => (
            <button
              key={key}
              onClick={() => setTab(key)}
              className={cn(
                "px-3 py-1.5 rounded-md transition-colors",
                tab === key
                  ? "bg-white text-slate-900 shadow-xs"
                  : "text-slate-600 hover:text-slate-900"
              )}
            >
              {label}
            </button>
          ))}
        </div>

        <div className="relative flex-1 min-w-[200px]">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Tìm theo vị trí, công ty, kỹ năng..."
            className="w-full pl-9 pr-3 py-1.5 text-sm rounded-lg border border-slate-200 focus:outline-none focus:ring-2 focus:ring-slate-900"
          />
        </div>

        <select
          value={minScore}
          onChange={(e) => setMinScore(Number(e.target.value))}
          className="text-sm rounded-lg border border-slate-200 px-2.5 py-1.5 bg-white"
        >
          <option value={0}>Mọi Fit Score</option>
          <option value={60}>Fit &ge; 60</option>
          <option value={70}>Fit &ge; 70</option>
          <option value={80}>Fit &ge; 80</option>
        </select>

        <select
          value={maxBeRisk}
          onChange={(e) => setMaxBeRisk(e.target.value as BeRiskLevel | "")}
          className="text-sm rounded-lg border border-slate-200 px-2.5 py-1.5 bg-white"
        >
          <option value="">Mọi mức BE</option>
          <option value="none">Chỉ BE: Không cần</option>
          <option value="basic">BE &le; Cơ bản (An toàn)</option>
          <option value="moderate">BE &le; Trung bình</option>
        </select>

        <select
          value={roleType}
          onChange={(e) => setRoleType(e.target.value as RoleType | "")}
          className="text-sm rounded-lg border border-slate-200 px-2.5 py-1.5 bg-white"
        >
          <option value="">Mọi mảng</option>
          <option value="web">Web / Frontend</option>
          <option value="mobile">Mobile</option>
          <option value="web_mobile">Web + Mobile</option>
          <option value="fullstack">Fullstack</option>
        </select>

        <select
          value={locationFilter}
          onChange={(e) => setLocationFilter(e.target.value)}
          className="text-sm rounded-lg border border-slate-200 px-2.5 py-1.5 bg-white"
        >
          <option value="">Mọi khu vực</option>
          <option value="hcm">TP. Hồ Chí Minh</option>
          <option value="vn">Việt Nam / Worldwide</option>
          <option value="remote">Chỉ Remote</option>
        </select>
      </div>

      {/* Keyboard shortcut hint */}
      <div className="flex items-center gap-2 text-xs text-slate-500">
        <Keyboard className="w-3.5 h-3.5" />
        <span>
          Phím tắt duyệt nhanh: <kbd className="px-1.5 py-0.5 bg-white border rounded">J</kbd> /{" "}
          <kbd className="px-1.5 py-0.5 bg-white border rounded">K</kbd> chọn dòng ·{" "}
          <kbd className="px-1.5 py-0.5 bg-white border rounded">A</kbd> đưa vào Chờ Apply ·{" "}
          <kbd className="px-1.5 py-0.5 bg-white border rounded">X</kbd> Ẩn ·{" "}
          <kbd className="px-1.5 py-0.5 bg-white border rounded">Enter</kbd> mở chi tiết
        </span>
      </div>

      {/* Job List */}
      {loading ? (
        <div className="bg-white rounded-xl border border-slate-200 p-12 text-center text-slate-500 text-sm">
          Đang tải danh sách job...
        </div>
      ) : jobs.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-12 text-center space-y-3">
          <Sparkles className="w-8 h-8 text-amber-500 mx-auto" />
          <div className="font-semibold text-slate-800">
            Chưa có job nào trong mục này
          </div>
          <p className="text-sm text-slate-500 max-w-md mx-auto">
            Bấm <strong>“Đồng bộ Gmail + RSS”</strong> để tự động kéo job mới,
            hoặc bấm <strong>“Dán JD nhanh”</strong> để test ngay với 1 JD bất
            kỳ.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {jobs.map((job, idx) => {
            const selected = idx === selectedIndex;
            const beMeta = BE_RISK_META[job.be_risk];
            const scoreColor =
              job.fit_score >= 75
                ? "bg-emerald-600 text-white"
                : job.fit_score >= 55
                  ? "bg-amber-500 text-white"
                  : "bg-slate-400 text-white";

            return (
              <div
                key={job.id}
                onClick={() => setSelectedIndex(idx)}
                className={cn(
                  "bg-white rounded-xl border p-4 transition-all cursor-pointer",
                  selected
                    ? "border-slate-900 ring-1 ring-slate-900 shadow-xs"
                    : "border-slate-200 hover:border-slate-300"
                )}
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="flex items-start gap-3.5 min-w-0">
                    <div
                      className={cn(
                        "w-12 h-12 rounded-xl flex flex-col items-center justify-center shrink-0 font-bold",
                        scoreColor
                      )}
                    >
                      <span className="text-base leading-none">
                        {job.fit_score}
                      </span>
                      <span className="text-[9px] uppercase opacity-90">
                        Fit
                      </span>
                    </div>

                    <div className="min-w-0 space-y-1.5">
                      <div className="flex flex-wrap items-center gap-2">
                        <Link
                          href={`/jobs/${job.id}`}
                          className="font-semibold text-slate-900 hover:underline truncate"
                        >
                          {job.title}
                        </Link>
                        <span
                          className={cn(
                            "text-xs px-2 py-0.5 rounded-full border font-medium",
                            beMeta.badgeClass
                          )}
                        >
                          {beMeta.label}
                        </span>
                        <span className="text-xs px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 font-medium">
                          {ROLE_TYPE_META[job.role_type]}
                        </span>
                      </div>

                      <div className="text-xs text-slate-500 flex flex-wrap items-center gap-x-3 gap-y-1">
                        <span className="font-medium text-slate-700">
                          {job.company}
                        </span>
                        {job.salary && <span>💰 {job.salary}</span>}
                        {job.location && <span>📍 {job.location}</span>}
                        <span>Nguồn: {job.source}</span>
                        <span>{formatShortDate(job.created_at)}</span>
                      </div>

                      {job.ai_analysis?.short_reason && (
                        <p className="text-sm text-slate-700">
                          {job.ai_analysis.short_reason}
                        </p>
                      )}

                      {job.ai_analysis?.red_flags &&
                        job.ai_analysis.red_flags.length > 0 && (
                          <div className="flex flex-wrap gap-1.5 pt-0.5">
                            {job.ai_analysis.red_flags
                              .slice(0, 2)
                              .map((rf, i) => (
                                <span
                                  key={i}
                                  className="inline-flex items-center gap-1 text-xs text-rose-700 bg-rose-50 border border-rose-200 px-2 py-0.5 rounded-md"
                                >
                                  <AlertTriangle className="w-3 h-3 shrink-0" />
                                  {rf}
                                </span>
                              ))}
                          </div>
                        )}
                    </div>
                  </div>

                  {/* Quick Actions */}
                  <div className="flex items-center gap-1.5 shrink-0">
                    {job.url && (
                      <a
                        href={job.url}
                        target="_blank"
                        rel="noreferrer"
                        onClick={(e) => e.stopPropagation()}
                        title="Mở link JD gốc"
                        className="p-2 rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-50"
                      >
                        <ExternalLink className="w-4 h-4" />
                      </a>
                    )}
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        moveJob(job.id, "shortlist");
                      }}
                      title="Đưa vào Chờ Apply (Phím A)"
                      className="px-2.5 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-medium flex items-center gap-1"
                    >
                      <Check className="w-3.5 h-3.5" />
                      Apply
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        moveJob(
                          job.id,
                          job.status === "archived" ? "inbox" : "archived"
                        );
                      }}
                      title="Ẩn job này (Phím X)"
                      className="p-2 rounded-lg border border-slate-200 text-slate-500 hover:bg-slate-100"
                    >
                      <Archive className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      <PasteJdModal
        open={pasteOpen}
        onClose={() => setPasteOpen(false)}
        onCreated={() => loadJobs()}
      />
    </div>
  );
}
