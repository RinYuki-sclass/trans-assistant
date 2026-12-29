"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import {
  AlertCircle,
  ArrowRight,
  Building2,
  ExternalLink,
} from "lucide-react";
import {
  BE_RISK_META,
  cn,
  daysSince,
  JOB_STATUS_META,
} from "@/lib/utils";
import type { JobRecord, JobStatus } from "@/types/job";

const KANBAN_COLUMNS: JobStatus[] = [
  "shortlist",
  "applied",
  "hr_screen",
  "tech_interview",
  "offer",
  "rejected",
];

export default function KanbanPage() {
  const [jobs, setJobs] = useState<JobRecord[]>([]);
  const [loading, setLoading] = useState(true);

  const loadJobs = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch("/api/jobs?status=kanban");
      const data = await res.json();
      setJobs(data.jobs || []);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadJobs();
  }, [loadJobs]);

  async function changeStatus(jobId: number, status: JobStatus) {
    setJobs((prev) =>
      prev.map((j) =>
        j.id === jobId
          ? {
              ...j,
              status,
              applied_at:
                status === "applied" && !j.applied_at
                  ? new Date().toISOString()
                  : j.applied_at,
            }
          : j
      )
    );
    await fetch(`/api/jobs/${jobId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    });
  }

  const appliedTotal = jobs.filter((j) =>
    ["applied", "hr_screen", "tech_interview", "offer", "rejected"].includes(
      j.status
    )
  ).length;
  const interviewTotal = jobs.filter((j) =>
    ["hr_screen", "tech_interview", "offer"].includes(j.status)
  ).length;
  const offerTotal = jobs.filter((j) => j.status === "offer").length;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Kanban Theo dõi Ứng tuyển
          </h1>
          <p className="text-sm text-slate-500">
            Tự động cảnh báo các job đã nộp quá 7 ngày chưa có phản hồi để nhắn
            follow-up.
          </p>
        </div>

        <div className="flex items-center gap-3 text-xs bg-white border border-slate-200 rounded-xl px-4 py-2.5">
          <div>
            <span className="text-slate-500">Đã nộp:</span>{" "}
            <strong className="text-slate-900">{appliedTotal}</strong>
          </div>
          <span className="text-slate-300">→</span>
          <div>
            <span className="text-slate-500">Phỏng vấn:</span>{" "}
            <strong className="text-indigo-700">{interviewTotal}</strong>
          </div>
          <span className="text-slate-300">→</span>
          <div>
            <span className="text-slate-500">Offer:</span>{" "}
            <strong className="text-emerald-700">{offerTotal}</strong>
          </div>
        </div>
      </div>

      {loading ? (
        <div className="bg-white rounded-xl border border-slate-200 p-12 text-center text-slate-500 text-sm">
          Đang tải bảng Kanban...
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {KANBAN_COLUMNS.map((colStatus, colIdx) => {
            const colJobs = jobs.filter((j) => j.status === colStatus);
            const meta = JOB_STATUS_META[colStatus];
            const nextStatus = KANBAN_COLUMNS[colIdx + 1];

            return (
              <div
                key={colStatus}
                className="bg-slate-100/80 rounded-xl border border-slate-200 p-3 flex flex-col gap-3 min-h-[260px]"
              >
                <div className="flex items-center justify-between px-1">
                  <span
                    className={cn(
                      "text-xs font-semibold px-2.5 py-1 rounded-full border",
                      meta.color
                    )}
                  >
                    {meta.label}
                  </span>
                  <span className="text-xs font-semibold text-slate-500">
                    {colJobs.length}
                  </span>
                </div>

                {colJobs.length === 0 ? (
                  <div className="text-xs text-slate-400 text-center py-8 border border-dashed border-slate-300 rounded-lg">
                    Trống
                  </div>
                ) : (
                  <div className="space-y-2.5">
                    {colJobs.map((job) => {
                      const daysApplied =
                        colStatus === "applied"
                          ? daysSince(job.applied_at)
                          : null;
                      const needsFollowUp =
                        daysApplied !== null && daysApplied >= 7;

                      return (
                        <div
                          key={job.id}
                          className={cn(
                            "bg-white rounded-lg border p-3 shadow-2xs space-y-2",
                            needsFollowUp
                              ? "border-amber-400 ring-1 ring-amber-200"
                              : "border-slate-200"
                          )}
                        >
                          <div className="flex items-start justify-between gap-2">
                            <Link
                              href={`/jobs/${job.id}`}
                              className="font-semibold text-sm text-slate-900 hover:underline leading-snug"
                            >
                              {job.title}
                            </Link>
                            <span className="text-xs font-bold px-1.5 py-0.5 rounded bg-slate-900 text-white shrink-0">
                              {job.fit_score}
                            </span>
                          </div>

                          <div className="text-xs text-slate-500 flex items-center gap-1.5">
                            <Building2 className="w-3.5 h-3.5 shrink-0" />
                            <span className="truncate">{job.company}</span>
                          </div>

                          <div className="flex flex-wrap items-center gap-1.5">
                            <span
                              className={cn(
                                "text-[11px] px-2 py-0.5 rounded-full border",
                                BE_RISK_META[job.be_risk].badgeClass
                              )}
                            >
                              {BE_RISK_META[job.be_risk].label}
                            </span>
                            {job.salary && (
                              <span className="text-[11px] text-slate-600 bg-slate-100 px-2 py-0.5 rounded-full">
                                {job.salary}
                              </span>
                            )}
                          </div>

                          {needsFollowUp && (
                            <div className="flex items-center gap-1 text-[11px] text-amber-800 bg-amber-50 border border-amber-200 rounded px-2 py-1">
                              <AlertCircle className="w-3.5 h-3.5 shrink-0" />
                              Đã nộp {daysApplied} ngày — nên nhắn follow-up HR!
                            </div>
                          )}

                          <div className="pt-1 flex items-center justify-between gap-2 border-t border-slate-100">
                            <select
                              value={job.status}
                              onChange={(e) =>
                                changeStatus(
                                  job.id,
                                  e.target.value as JobStatus
                                )
                              }
                              className="text-xs border border-slate-200 rounded px-1.5 py-1 bg-slate-50 text-slate-700"
                            >
                              {KANBAN_COLUMNS.map((st) => (
                                <option key={st} value={st}>
                                  {JOB_STATUS_META[st].label}
                                </option>
                              ))}
                              <option value="archived">Ẩn</option>
                            </select>

                            <div className="flex items-center gap-1">
                              {job.url && (
                                <a
                                  href={job.url}
                                  target="_blank"
                                  rel="noreferrer"
                                  className="p-1 text-slate-400 hover:text-slate-700"
                                >
                                  <ExternalLink className="w-3.5 h-3.5" />
                                </a>
                              )}
                              {nextStatus && colStatus !== "offer" && (
                                <button
                                  onClick={() =>
                                    changeStatus(job.id, nextStatus)
                                  }
                                  title={`Chuyển sang ${JOB_STATUS_META[nextStatus].label}`}
                                  className="text-xs px-2 py-1 rounded bg-slate-900 text-white hover:bg-slate-800 flex items-center gap-1"
                                >
                                  Tiếp
                                  <ArrowRight className="w-3 h-3" />
                                </button>
                              )}
                            </div>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
