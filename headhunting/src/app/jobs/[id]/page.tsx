"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import {
  ArrowLeft,
  Sparkles,
  ExternalLink,
  CheckCircle2,
  AlertTriangle,
  Copy,
  Check,
  Loader2,
  ShieldAlert,
  Trash2,
  Save,
} from "lucide-react";
import {
  BE_RISK_META,
  cn,
  JOB_STATUS_META,
  ROLE_TYPE_META,
} from "@/lib/utils";
import type { JobRecord, JobStatus } from "@/types/job";

type DetailTab = "analysis" | "cv" | "interview" | "notes";

export default function JobDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const [job, setJob] = useState<JobRecord | null>(null);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<DetailTab>("analysis");
  const [aiLoading, setAiLoading] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  // Notes form
  const [notes, setNotes] = useState("");
  const [hrContact, setHrContact] = useState("");
  const [savingNotes, setSavingNotes] = useState(false);

  const loadJob = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch(`/api/jobs/${params.id}`);
      if (!res.ok) {
        setJob(null);
        return;
      }
      const data = await res.json();
      setJob(data.job);
      setNotes(data.job.notes || "");
      setHrContact(data.job.hr_contact || "");
    } finally {
      setLoading(false);
    }
  }, [params.id]);

  useEffect(() => {
    loadJob();
  }, [loadJob]);

  async function runAiAction(
    action: "reanalyze" | "cv_tailor" | "interview_prep"
  ) {
    setError(null);
    setAiLoading(action);
    try {
      const res = await fetch(`/api/jobs/${params.id}/ai`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Lỗi gọi Gemini");
      setJob(data.job);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Lỗi gọi AI");
    } finally {
      setAiLoading(null);
    }
  }

  async function updateStatus(status: JobStatus) {
    const res = await fetch(`/api/jobs/${params.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    });
    if (res.ok) {
      const data = await res.json();
      setJob(data.job);
    }
  }

  async function saveNotes() {
    setSavingNotes(true);
    try {
      const res = await fetch(`/api/jobs/${params.id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ notes, hr_contact: hrContact || null }),
      });
      if (res.ok) {
        const data = await res.json();
        setJob(data.job);
      }
    } finally {
      setSavingNotes(false);
    }
  }

  async function handleDelete() {
    if (!confirm("Xóa vĩnh viễn job này khỏi database local?")) return;
    await fetch(`/api/jobs/${params.id}`, { method: "DELETE" });
    router.push("/");
  }

  function copyText(text: string) {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  }

  if (loading) {
    return (
      <div className="p-10 text-center text-slate-500 text-sm">
        Đang tải chi tiết job...
      </div>
    );
  }

  if (!job) {
    return (
      <div className="p-10 text-center space-y-3">
        <div className="text-slate-700 font-semibold">Không tìm thấy job.</div>
        <Link href="/" className="text-sm text-indigo-600 hover:underline">
          ← Quay lại Inbox
        </Link>
      </div>
    );
  }

  const analysis = job.ai_analysis;

  return (
    <div className="space-y-5">
      {/* Top Bar */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1.5">
          <Link
            href="/"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-500 hover:text-slate-900"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Quay lại Inbox
          </Link>
          <h1 className="text-2xl font-bold text-slate-900">{job.title}</h1>
          <div className="flex flex-wrap items-center gap-2 text-sm text-slate-600">
            <span className="font-semibold text-slate-800">{job.company}</span>
            {job.salary && <span>· 💰 {job.salary}</span>}
            {job.location && <span>· 📍 {job.location}</span>}
            <span
              className={cn(
                "text-xs px-2 py-0.5 rounded-full border font-medium",
                BE_RISK_META[job.be_risk].badgeClass
              )}
            >
              {BE_RISK_META[job.be_risk].label}
            </span>
            <span className="text-xs px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 font-medium">
              {ROLE_TYPE_META[job.role_type]}
            </span>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            value={job.status}
            onChange={(e) => updateStatus(e.target.value as JobStatus)}
            className="text-sm font-medium rounded-lg border border-slate-200 bg-white px-3 py-2"
          >
            {(Object.keys(JOB_STATUS_META) as JobStatus[]).map((st) => (
              <option key={st} value={st}>
                {JOB_STATUS_META[st].label}
              </option>
            ))}
          </select>

          {job.url && (
            <a
              href={job.url}
              target="_blank"
              rel="noreferrer"
              className="px-3 py-2 rounded-lg border border-slate-200 bg-white hover:bg-slate-50 text-sm font-medium text-slate-700 flex items-center gap-1.5"
            >
              Mở JD gốc
              <ExternalLink className="w-4 h-4" />
            </a>
          )}

          <button
            onClick={handleDelete}
            title="Xóa job"
            className="p-2 rounded-lg border border-rose-200 text-rose-600 hover:bg-rose-50"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-2.5 text-sm text-rose-800">
          {error}
        </div>
      )}

      {/* Tabs */}
      <div className="border-b border-slate-200 flex gap-6 text-sm font-medium">
        {(
          [
            ["analysis", "1. Phân tích AI & JD"],
            ["cv", "2. Chỉnh CV & Nhắn HR"],
            ["interview", "3. Ôn Phỏng vấn (Chống tủ đè BE)"],
            ["notes", "4. Ghi chú cá nhân"],
          ] as const
        ).map(([key, label]) => (
          <button
            key={key}
            onClick={() => setTab(key)}
            className={cn(
              "pb-3 border-b-2 transition-colors",
              tab === key
                ? "border-slate-900 text-slate-900"
                : "border-transparent text-slate-500 hover:text-slate-800"
            )}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Tab 1: AI Analysis */}
      {tab === "analysis" && (
        <div className="space-y-5">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <div className="bg-white rounded-xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Tổng điểm Fit</div>
              <div className="text-3xl font-bold text-slate-900 mt-1">
                {job.fit_score}
                <span className="text-sm font-normal text-slate-400">/100</span>
              </div>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Khớp mảng Web</div>
              <div className="text-2xl font-bold text-sky-700 mt-1">
                {analysis?.scores.web_match ?? "—"}%
              </div>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Khớp mảng Mobile</div>
              <div className="text-2xl font-bold text-indigo-700 mt-1">
                {analysis?.scores.mobile_match ?? "—"}%
              </div>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Áp lực BE</div>
              <div className="text-2xl font-bold text-rose-600 mt-1">
                {analysis?.scores.be_pressure ?? "—"}%
              </div>
            </div>
          </div>

          <div className="flex justify-end">
            <button
              onClick={() => runAiAction("reanalyze")}
              disabled={aiLoading !== null}
              className="px-3.5 py-2 rounded-lg bg-white border border-slate-200 hover:bg-slate-50 text-sm font-medium flex items-center gap-2 disabled:opacity-60"
            >
              {aiLoading === "reanalyze" ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Sparkles className="w-4 h-4 text-amber-500" />
              )}
              Chấm điểm lại bằng Gemini
            </button>
          </div>

          {analysis && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-3">
                <h2 className="font-semibold text-slate-900">
                  Tóm tắt 3 dòng &amp; Điểm cộng
                </h2>
                <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                  {analysis.summary_3_lines.map((line, i) => (
                    <li key={i}>{line}</li>
                  ))}
                </ul>

                {analysis.green_flags.length > 0 && (
                  <div className="pt-2 space-y-1.5">
                    <div className="text-xs font-semibold text-emerald-700 uppercase">
                      Cờ xanh (Điểm cộng)
                    </div>
                    {analysis.green_flags.map((g, i) => (
                      <div
                        key={i}
                        className="text-sm text-emerald-900 bg-emerald-50 border border-emerald-200 rounded-lg px-3 py-1.5 flex items-start gap-2"
                      >
                        <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                        <span>{g}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-3">
                <h2 className="font-semibold text-slate-900">
                  Cờ đỏ &amp; Kỹ năng còn thiếu
                </h2>
                {analysis.red_flags.length === 0 ? (
                  <div className="text-sm text-emerald-700">
                    Không phát hiện cờ đỏ đáng kể.
                  </div>
                ) : (
                  <div className="space-y-1.5">
                    {analysis.red_flags.map((r, i) => (
                      <div
                        key={i}
                        className="text-sm text-rose-900 bg-rose-50 border border-rose-200 rounded-lg px-3 py-1.5 flex items-start gap-2"
                      >
                        <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                        <span>{r}</span>
                      </div>
                    ))}
                  </div>
                )}

                <div className="pt-2 space-y-2">
                  <div className="text-xs font-semibold text-slate-500 uppercase">
                    Kỹ năng khớp
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {analysis.matched_skills.map((s, i) => (
                      <span
                        key={i}
                        className="text-xs px-2 py-0.5 rounded-md bg-slate-100 text-slate-800 font-medium"
                      >
                        {s}
                      </span>
                    ))}
                  </div>
                </div>

                {analysis.missing_skills.length > 0 && (
                  <div className="pt-2 space-y-2">
                    <div className="text-xs font-semibold text-slate-500 uppercase">
                      Kỹ năng thiếu
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      {analysis.missing_skills.map((m, i) => (
                        <span
                          key={i}
                          className={cn(
                            "text-xs px-2 py-0.5 rounded-md border",
                            m.learnable_quickly
                              ? "bg-amber-50 text-amber-800 border-amber-200"
                              : "bg-rose-50 text-rose-800 border-rose-200"
                          )}
                        >
                          {m.skill}{" "}
                          {m.learnable_quickly ? "(Học nhanh được)" : "(Khó)"}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          <div className="bg-white rounded-xl border border-slate-200 p-5">
            <h2 className="font-semibold text-slate-900 mb-3">
              Nội dung JD gốc
            </h2>
            <pre className="whitespace-pre-wrap text-xs text-slate-700 font-mono bg-slate-50 p-4 rounded-lg border border-slate-100 max-h-[420px] overflow-y-auto">
              {job.raw_jd}
            </pre>
          </div>
        </div>
      )}

      {/* Tab 2: CV Tailor & HR Message */}
      {tab === "cv" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <p className="text-sm text-slate-600">
              Gemini đối chiếu profile 5 năm của bạn với JD để gợi ý điểm cần
              nhấn mạnh trong CV &amp; viết sẵn tin nhắn gửi HR.
            </p>
            <button
              onClick={() => runAiAction("cv_tailor")}
              disabled={aiLoading !== null}
              className="px-4 py-2 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-sm font-medium flex items-center gap-2 disabled:opacity-60"
            >
              {aiLoading === "cv_tailor" ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Sparkles className="w-4 h-4 text-amber-400" />
              )}
              {job.cv_tailor ? "Tạo lại gợi ý" : "Tạo gợi ý bằng Gemini"}
            </button>
          </div>

          {job.cv_tailor ? (
            <div className="space-y-4">
              <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-3">
                <div className="text-xs font-semibold text-slate-500 uppercase">
                  Tiêu đề CV gợi ý
                </div>
                <div className="text-base font-semibold text-slate-900">
                  {job.cv_tailor.headline_suggestion}
                </div>

                <div className="text-xs font-semibold text-slate-500 uppercase pt-2">
                  Bullet points nên đẩy lên đầu CV
                </div>
                <ul className="list-disc pl-5 space-y-1.5 text-sm text-slate-700">
                  {job.cv_tailor.bullet_points.map((b, i) => (
                    <li key={i}>{b}</li>
                  ))}
                </ul>

                <div className="text-xs font-semibold text-slate-500 uppercase pt-2">
                  Từ khóa nên chèn (chuẩn ATS)
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {job.cv_tailor.keywords_to_add.map((k, i) => (
                    <span
                      key={i}
                      className="text-xs px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-800 border border-indigo-200 font-medium"
                    >
                      {k}
                    </span>
                  ))}
                </div>
              </div>

              <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="font-semibold text-slate-900">
                    Tin nhắn mẫu gửi HR / LinkedIn
                  </div>
                  <button
                    onClick={() => copyText(job.cv_tailor!.hr_message)}
                    className="px-3 py-1.5 rounded-lg border border-slate-200 hover:bg-slate-50 text-xs font-medium flex items-center gap-1.5"
                  >
                    {copied ? (
                      <>
                        <Check className="w-3.5 h-3.5 text-emerald-600" />
                        Đã copy
                      </>
                    ) : (
                      <>
                        <Copy className="w-3.5 h-3.5" />
                        Copy tin nhắn
                      </>
                    )}
                  </button>
                </div>
                <div className="whitespace-pre-wrap text-sm text-slate-700 bg-slate-50 p-4 rounded-lg border border-slate-100">
                  {job.cv_tailor.hr_message}
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-xl border border-slate-200 p-10 text-center text-sm text-slate-500">
              Chưa có gợi ý chỉnh CV. Bấm nút <strong>“Tạo gợi ý bằng Gemini”</strong> ở góc trên.
            </div>
          )}
        </div>
      )}

      {/* Tab 3: Interview Prep */}
      {tab === "interview" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <p className="text-sm text-slate-600">
              Tạo câu hỏi ôn tập Web/Mobile chuyên sâu + bộ câu hỏi{" "}
              <strong>chống tủ đè BE cơ bản</strong> theo đúng tech stack của
              JD này.
            </p>
            <button
              onClick={() => runAiAction("interview_prep")}
              disabled={aiLoading !== null}
              className="px-4 py-2 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-sm font-medium flex items-center gap-2 disabled:opacity-60"
            >
              {aiLoading === "interview_prep" ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Sparkles className="w-4 h-4 text-amber-400" />
              )}
              {job.interview_prep ? "Tạo lại bộ câu hỏi" : "Sinh câu hỏi bằng Gemini"}
            </button>
          </div>

          {job.interview_prep ? (
            <div className="space-y-5">
              {/* BE Defense Section */}
              <div className="bg-amber-50/70 rounded-xl border border-amber-200 p-5 space-y-3">
                <div className="flex items-center gap-2 font-bold text-amber-900">
                  <ShieldAlert className="w-5 h-5 text-amber-600" />
                  Chống tủ đè BE cơ bản (hay bị hỏi ké)
                </div>
                <div className="space-y-3">
                  {job.interview_prep.be_defense_questions.map((q, i) => (
                    <div
                      key={i}
                      className="bg-white rounded-lg border border-amber-200/80 p-4 space-y-2"
                    >
                      <div className="font-semibold text-sm text-slate-900">
                        {i + 1}. {q.question}
                      </div>
                      <div className="text-xs text-slate-500">
                        Mục đích hỏi: {q.why_asked}
                      </div>
                      <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                        {q.key_points.map((kp, idx) => (
                          <li key={idx}>{kp}</li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              </div>

              {/* Web / Mobile Deep Questions */}
              <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-3">
                <div className="font-bold text-slate-900">
                  Câu hỏi chuyên sâu Web &amp; Mobile (Level 5 năm)
                </div>
                <div className="space-y-3">
                  {job.interview_prep.web_mobile_questions.map((q, i) => (
                    <div
                      key={i}
                      className="bg-slate-50 rounded-lg border border-slate-200 p-4 space-y-2"
                    >
                      <div className="font-semibold text-sm text-slate-900">
                        {i + 1}. {q.question}
                      </div>
                      <div className="text-xs text-slate-500">
                        Mục đích hỏi: {q.why_asked}
                      </div>
                      <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                        {q.key_points.map((kp, idx) => (
                          <li key={idx}>{kp}</li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              </div>

              {/* Questions to ask interviewer */}
              <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-2">
                <div className="font-bold text-slate-900">
                  Câu hỏi ngược lại công ty (để thăm dò áp lực BE &amp; OT)
                </div>
                <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1.5">
                  {job.interview_prep.questions_to_ask_interviewer.map(
                    (q, i) => (
                      <li key={i}>{q}</li>
                    )
                  )}
                </ul>
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-xl border border-slate-200 p-10 text-center text-sm text-slate-500">
              Chưa có bộ câu hỏi phỏng vấn. Bấm nút{" "}
              <strong>“Sinh câu hỏi bằng Gemini”</strong> ở góc trên.
            </div>
          )}
        </div>
      )}

      {/* Tab 4: Personal Notes */}
      {tab === "notes" && (
        <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-4 max-w-3xl">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Liên hệ HR / Recruiter (Tên, Zalo, Email, LinkedIn)
            </label>
            <input
              value={hrContact}
              onChange={(e) => setHrContact(e.target.value)}
              placeholder="VD: Ms. Lan - HR Tech - lan@company.com"
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Ghi chú quá trình phỏng vấn / mức lương deal / cảm nhận
            </label>
            <textarea
              rows={10}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Ghi lại lịch phỏng vấn, câu hỏi vòng 1, mức lương mong muốn..."
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
            />
          </div>

          <button
            onClick={saveNotes}
            disabled={savingNotes}
            className="px-4 py-2 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-sm font-medium flex items-center gap-2 disabled:opacity-60"
          >
            <Save className="w-4 h-4" />
            {savingNotes ? "Đang lưu..." : "Lưu ghi chú"}
          </button>
        </div>
      )}
    </div>
  );
}
