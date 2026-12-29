"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import {
  Inbox,
  Kanban,
  UserCog,
  Sparkles,
  Mail,
  Send,
  Radar,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface StatusSummary {
  config: {
    geminiConfigured: boolean;
    gmailConfigured: boolean;
    telegramConfigured: boolean;
  };
  counts: {
    inbox: number;
    shortlist: number;
    applied: number;
    interview: number;
    offer: number;
  };
}

export function SidebarNav() {
  const pathname = usePathname();
  const [status, setStatus] = useState<StatusSummary | null>(null);

  useEffect(() => {
    fetch("/api/status")
      .then((r) => r.json())
      .then((d) => setStatus(d))
      .catch(() => {});
  }, [pathname]);

  const navItems = [
    {
      href: "/",
      label: "Inbox Sàng lọc",
      icon: Inbox,
      badge: status?.counts.inbox ?? 0,
    },
    {
      href: "/kanban",
      label: "Kanban Theo dõi",
      icon: Kanban,
      badge:
        (status?.counts.shortlist ?? 0) +
        (status?.counts.applied ?? 0) +
        (status?.counts.interview ?? 0),
    },
    {
      href: "/profile",
      label: "Hồ sơ & Bộ lọc",
      icon: UserCog,
      badge: null,
    },
  ];

  return (
    <aside className="w-60 shrink-0 border-r border-slate-200 bg-white flex flex-col justify-between min-h-screen sticky top-0 h-screen">
      <div>
        <div className="px-5 py-5 border-b border-slate-100 flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-lg bg-slate-900 text-white flex items-center justify-center">
            <Radar className="w-5 h-5" />
          </div>
          <div>
            <div className="font-bold text-slate-900 leading-tight">
              JobRadar Local
            </div>
            <div className="text-xs text-slate-500">
              Web &amp; Mobile (5 năm)
            </div>
          </div>
        </div>

        <nav className="p-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active =
              item.href === "/"
                ? pathname === "/"
                : pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex items-center justify-between px-3 py-2.5 rounded-lg text-sm font-medium transition-colors",
                  active
                    ? "bg-slate-900 text-white"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                )}
              >
                <span className="flex items-center gap-2.5">
                  <Icon className="w-4 h-4" />
                  {item.label}
                </span>
                {item.badge !== null && item.badge > 0 && (
                  <span
                    className={cn(
                      "text-xs px-2 py-0.5 rounded-full font-semibold",
                      active
                        ? "bg-white/20 text-white"
                        : "bg-slate-100 text-slate-700"
                    )}
                  >
                    {item.badge}
                  </span>
                )}
              </Link>
            );
          })}
        </nav>
      </div>

      <div className="p-4 border-t border-slate-100 space-y-2 text-xs">
        <div className="font-semibold text-slate-500 uppercase tracking-wider text-[10px]">
          Trạng thái kết nối
        </div>
        <div className="flex items-center justify-between text-slate-600">
          <span className="flex items-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5 text-amber-500" />
            Gemini AI Studio
          </span>
          <span
            className={cn(
              "px-1.5 py-0.5 rounded font-medium",
              status?.config.geminiConfigured
                ? "bg-emerald-50 text-emerald-700"
                : "bg-rose-50 text-rose-700"
            )}
          >
            {status?.config.geminiConfigured ? "Sẵn sàng" : "Chưa có key"}
          </span>
        </div>
        <div className="flex items-center justify-between text-slate-600">
          <span className="flex items-center gap-1.5">
            <Mail className="w-3.5 h-3.5 text-sky-500" />
            Gmail JobAlerts
          </span>
          <span
            className={cn(
              "px-1.5 py-0.5 rounded font-medium",
              status?.config.gmailConfigured
                ? "bg-emerald-50 text-emerald-700"
                : "bg-slate-100 text-slate-500"
            )}
          >
            {status?.config.gmailConfigured ? "Sẵn sàng" : "Chưa bật"}
          </span>
        </div>
        <div className="flex items-center justify-between text-slate-600">
          <span className="flex items-center gap-1.5">
            <Send className="w-3.5 h-3.5 text-indigo-500" />
            Telegram Alert
          </span>
          <span
            className={cn(
              "px-1.5 py-0.5 rounded font-medium",
              status?.config.telegramConfigured
                ? "bg-emerald-50 text-emerald-700"
                : "bg-slate-100 text-slate-500"
            )}
          >
            {status?.config.telegramConfigured ? "Đã bật" : "Tùy chọn"}
          </span>
        </div>
      </div>
    </aside>
  );
}
