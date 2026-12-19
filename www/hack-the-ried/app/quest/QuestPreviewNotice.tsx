"use client";

import { Eye, LogOut } from "lucide-react";

/** Shown to sessions opened with a preview key: every quest is already open for them. */
export default function QuestPreviewNotice({ email, onLogout }: { email: string; onLogout: () => void }) {
  return (
    <div role="status" className="flex flex-col gap-3 rounded-2xl border-2 border-amber-400/60 bg-amber-400/10 p-4 sm:flex-row sm:items-center sm:justify-between sm:p-5">
      <div className="flex items-start gap-3">
        <Eye className="mt-0.5 size-5 shrink-0 text-amber-300" aria-hidden="true" />
        <div>
          <p className="font-bold text-amber-100">Vorschaumodus – alle Quests sind für dich schon offen</p>
          <p className="mt-1 break-all text-sm text-amber-200/80">Angemeldet mit {email}</p>
        </div>
      </div>
      <button type="button" onClick={onLogout} className="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-xl border border-amber-400/50 px-4 py-2 text-sm font-semibold text-amber-100 hover:bg-amber-400/15">
        <LogOut className="size-4" aria-hidden="true" /> Abmelden
      </button>
    </div>
  );
}
