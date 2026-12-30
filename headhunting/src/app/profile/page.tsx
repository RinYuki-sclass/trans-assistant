"use client";

import { useEffect, useState } from "react";
import { Save, CheckCircle2, Info } from "lucide-react";
import type { UserProfile } from "@/types/job";

function splitCsv(value: string): string[] {
  return value
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

export default function ProfilePage() {
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [webSkillsText, setWebSkillsText] = useState("");
  const [mobileSkillsText, setMobileSkillsText] = useState("");
  const [beSkillsText, setBeSkillsText] = useState("");
  const [includeKwText, setIncludeKwText] = useState("");
  const [excludeKwText, setExcludeKwText] = useState("");
  const [saving, setSaving] = useState(false);
  const [savedOk, setSavedOk] = useState(false);

  useEffect(() => {
    fetch("/api/profile")
      .then((r) => r.json())
      .then((p: UserProfile) => {
        setProfile(p);
        setWebSkillsText(p.web_skills.join(", "));
        setMobileSkillsText(p.mobile_skills.join(", "));
        setBeSkillsText(p.basic_be_skills.join(", "));
        setIncludeKwText(p.include_keywords.join(", "));
        setExcludeKwText(p.exclude_keywords.join(", "));
      });
  }, []);

  if (!profile) {
    return (
      <div className="p-10 text-center text-slate-500 text-sm">
        Đang tải hồ sơ...
      </div>
    );
  }

  function toggleRss(source: string) {
    if (!profile) return;
    const exists = profile.rss_sources_enabled.includes(source);
    const next = exists
      ? profile.rss_sources_enabled.filter((s) => s !== source)
      : [...profile.rss_sources_enabled, source];
    setProfile({ ...profile, rss_sources_enabled: next });
  }

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    if (!profile) return;
    setSaving(true);
    setSavedOk(false);
    try {
      const res = await fetch("/api/profile", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: profile.full_name,
          headline: profile.headline,
          years_experience: Number(profile.years_experience),
          summary_md: profile.summary_md,
          web_skills: splitCsv(webSkillsText),
          mobile_skills: splitCsv(mobileSkillsText),
          basic_be_skills: splitCsv(beSkillsText),
          include_keywords: splitCsv(includeKwText),
          exclude_keywords: splitCsv(excludeKwText),
          target_salary: profile.target_salary,
          preferred_work_mode: profile.preferred_work_mode,
          min_fit_score_alert: Number(profile.min_fit_score_alert),
          rss_sources_enabled: profile.rss_sources_enabled,
        }),
      });
      if (res.ok) {
        const updated = await res.json();
        setProfile(updated);
        setSavedOk(true);
        setTimeout(() => setSavedOk(false), 2500);
      }
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">
          Hồ sơ &amp; Tiêu chí Lọc AI
        </h1>
        <p className="text-sm text-slate-500">
          Gemini sẽ dựa trực tiếp vào thông tin ở đây để chấm Fit Score, gắn cờ
          BE nặng và gợi ý sửa CV cho từng JD.
        </p>
      </div>

      <form
        onSubmit={handleSave}
        className="bg-white rounded-xl border border-slate-200 p-6 space-y-5"
      >
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Tiêu đề vị trí mục tiêu
            </label>
            <input
              value={profile.headline}
              onChange={(e) =>
                setProfile({ ...profile, headline: e.target.value })
              }
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Số năm kinh nghiệm
            </label>
            <input
              type="number"
              min={0}
              max={40}
              value={profile.years_experience}
              onChange={(e) =>
                setProfile({
                  ...profile,
                  years_experience: Number(e.target.value),
                })
              }
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Mức lương mong muốn
            </label>
            <input
              value={profile.target_salary}
              onChange={(e) =>
                setProfile({ ...profile, target_salary: e.target.value })
              }
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Hình thức làm việc (Remote / Hybrid / Khu vực)
            </label>
            <input
              value={profile.preferred_work_mode}
              onChange={(e) =>
                setProfile({ ...profile, preferred_work_mode: e.target.value })
              }
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-600 mb-1">
            Kỹ năng Web (phân cách bởi dấu phẩy)
          </label>
          <input
            value={webSkillsText}
            onChange={(e) => setWebSkillsText(e.target.value)}
            className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-600 mb-1">
            Kỹ năng Mobile (phân cách bởi dấu phẩy)
          </label>
          <input
            value={mobileSkillsText}
            onChange={(e) => setMobileSkillsText(e.target.value)}
            className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-600 mb-1">
            Kiến thức BE mức cơ bản đang có
          </label>
          <input
            value={beSkillsText}
            onChange={(e) => setBeSkillsText(e.target.value)}
            className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-600 mb-1">
            Tóm tắt kinh nghiệm 5 năm &amp; dự án tiêu biểu (Master Profile cho
            AI đọc)
          </label>
          <textarea
            rows={7}
            value={profile.summary_md}
            onChange={(e) =>
              setProfile({ ...profile, summary_md: e.target.value })
            }
            className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm font-mono"
          />
        </div>

        <hr className="border-slate-100" />

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Từ khóa bắt buộc (Tầng 1 lọc 0-token)
            </label>
            <textarea
              rows={3}
              value={includeKwText}
              onChange={(e) => setIncludeKwText(e.target.value)}
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Từ khóa né trong tiêu đề (loại thẳng không tốn quota AI)
            </label>
            <textarea
              rows={3}
              value={excludeKwText}
              onChange={(e) => setExcludeKwText(e.target.value)}
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 items-center">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-2">
              Nguồn RSS / API Remote bật khi Đồng bộ
            </label>
            <div className="flex flex-wrap gap-3 text-sm">
              {[
                ["remoteok", "RemoteOK API"],
                ["remotive", "Remotive API"],
                ["wwr", "We Work Remotely (FE)"],
              ].map(([key, label]) => (
                <label key={key} className="inline-flex items-center gap-1.5">
                  <input
                    type="checkbox"
                    checked={profile.rss_sources_enabled.includes(key)}
                    onChange={() => toggleRss(key)}
                  />
                  <span>{label}</span>
                </label>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Ngưỡng Fit Score bắn thông báo Telegram (0–100)
            </label>
            <input
              type="number"
              min={0}
              max={100}
              value={profile.min_fit_score_alert}
              onChange={(e) =>
                setProfile({
                  ...profile,
                  min_fit_score_alert: Number(e.target.value),
                })
              }
              className="w-32 rounded-lg border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div className="flex items-center gap-3 pt-2">
          <button
            type="submit"
            disabled={saving}
            className="px-5 py-2.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-sm font-medium flex items-center gap-2 disabled:opacity-60"
          >
            <Save className="w-4 h-4" />
            {saving ? "Đang lưu..." : "Lưu Hồ sơ & Bộ lọc"}
          </button>

          {savedOk && (
            <span className="text-sm text-emerald-700 flex items-center gap-1 font-medium">
              <CheckCircle2 className="w-4 h-4" />
              Đã lưu thành công!
            </span>
          )}
        </div>
      </form>

      {/* Setup Guide */}
      <div className="bg-slate-900 text-slate-100 rounded-xl p-5 space-y-2.5 text-sm">
        <div className="flex items-center gap-2 font-semibold text-white">
          <Info className="w-4 h-4 text-sky-400" />
          Hướng dẫn bật Tự động hóa Local (chỉ làm 1 lần)
        </div>
        <ol className="list-decimal pl-5 space-y-1.5 text-slate-300 text-xs leading-relaxed">
          <li>
            Copy file <code className="text-amber-300">.env.example</code> thành{" "}
            <code className="text-amber-300">.env.local</code> và điền{" "}
            <code className="text-amber-300">GEMINI_API_KEY</code> (Google AI
            Studio Free).
          </li>
          <li>
            Để tự kéo job từ LinkedIn/ITviec/TopCV/TopDev: bật{" "}
            <strong>Job Alert qua Email</strong> trên các sàn đó, tạo Filter
            Gmail gom vào nhãn <code className="text-amber-300">JobAlerts</code>
            , rồi điền{" "}
            <code className="text-amber-300">GMAIL_USER</code> +{" "}
            <code className="text-amber-300">GMAIL_APP_PASSWORD</code> vào{" "}
            <code className="text-amber-300">.env.local</code>.
          </li>
          <li>
            Nếu muốn bấm 1 nút lưu JD bất kỳ khi lướt web: mở{" "}
            <code className="text-amber-300">chrome://extensions</code> → bật{" "}
            <strong>Developer mode</strong> → <strong>Load unpacked</strong> →
            chọn thư mục{" "}
            <code className="text-amber-300">chrome-extension/</code> trong
            project này.
          </li>
        </ol>
      </div>
    </div>
  );
}
