"use client";

import { useState } from "react";
import { X, Sparkles, Loader2 } from "lucide-react";
import type { JobRecord } from "@/types/job";

interface PasteJdModalProps {
  open: boolean;
  onClose: () => void;
  onCreated: (job: JobRecord) => void;
}

export function PasteJdModal({ open, onClose, onCreated }: PasteJdModalProps) {
  const [url, setUrl] = useState("");
  const [rawJd, setRawJd] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!open) return null;

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    if (rawJd.trim().length < 20) {
      setError("Hãy dán nội dung JD (tối thiểu 20 ký tự).");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch("/api/jobs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          url: url.trim() || null,
          raw_jd: rawJd.trim(),
          use_ai: true,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || "Không thể phân tích JD");
      }
      setUrl("");
      setRawJd("");
      onCreated(data.job);
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Đã có lỗi xảy ra");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white rounded-xl border border-slate-200 shadow-xl w-full max-w-2xl overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
          <div className="flex items-center gap-2 font-semibold text-slate-900">
            <Sparkles className="w-4 h-4 text-amber-500" />
            Dán JD nhanh để Gemini bóc tách &amp; chấm điểm
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-600 p-1 rounded-lg"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-5 space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Link JD gốc (tùy chọn)
            </label>
            <input
              type="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://itviec.com/it-jobs/..."
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Nội dung JD (Ctrl+A, Ctrl+C nguyên trang web dán thẳng vào đây)
            </label>
            <textarea
              rows={10}
              value={rawJd}
              onChange={(e) => setRawJd(e.target.value)}
              placeholder="Dán toàn bộ mô tả công việc vào đây..."
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900 font-mono"
            />
          </div>

          {error && (
            <div className="text-sm text-rose-700 bg-rose-50 border border-rose-200 rounded-lg px-3 py-2">
              {error}
            </div>
          )}

          <div className="flex items-center justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100 rounded-lg"
            >
              Hủy
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-2 text-sm font-medium text-white bg-slate-900 hover:bg-slate-800 rounded-lg flex items-center gap-2 disabled:opacity-60"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Đang chấm điểm AI...
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  Phân tích &amp; Lưu
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
