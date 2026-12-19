"use client";

import { siteOrigin } from "@/lib/siteOrigin";
import { Check, Copy, HeartHandshake, MessageCircle } from "lucide-react";
import { useId, useRef, useState } from "react";

export function questInviteLink(code: string) {
  return `${siteOrigin}/quest?von=${encodeURIComponent(code)}`;
}

function counterText(count: number) {
  if (count <= 0) return "Über deinen Link ist noch niemand dabei – kennst du jemanden, der Lust auf Rätsel hat?";
  if (count === 1) return "Über deinen Link ist schon 1 Person dabei – danke!";
  return `Über deinen Link sind schon ${count} Leute dabei – danke!`;
}

/** "Lade Freunde ein": personal invitation link with copy and WhatsApp share. */
export default function QuestInviteBox({ code, referredCount }: { code: string; referredCount: number }) {
  const id = useId();
  const inputRef = useRef<HTMLInputElement>(null);
  const [copyState, setCopyState] = useState<"idle" | "copied" | "manual">("idle");
  const link = questInviteLink(code);
  const shareText = `Ich mache bei der HackTheRied Quest mit: Alle zwei Tage um 14 Uhr gibt es ein kleines Rätsel rund um Daten, Sensoren und Code aus dem Ried. Kostenlos und ohne Vorkenntnisse – mach mit: ${link}`;

  async function copy() {
    try {
      await navigator.clipboard.writeText(link);
      setCopyState("copied");
    } catch {
      // Without clipboard access, select the text so it can be copied by hand.
      inputRef.current?.select();
      setCopyState("manual");
    }
    window.setTimeout(() => setCopyState("idle"), 4000);
  }

  return (
    <section aria-labelledby={`${id}-title`} className="rounded-3xl border border-emerald-500/20 bg-slate-900/60 p-5 sm:p-7">
      <h2 id={`${id}-title`} className="flex items-center gap-2 text-lg font-semibold"><HeartHandshake className="size-5 text-emerald-400" aria-hidden="true" /> Lade Freunde ein</h2>
      <p className="mt-1 text-sm leading-relaxed text-slate-400">Gemeinsam rätselt es sich besser. Schick deinen persönlichen Link an Leute, die Lust auf IT, Daten und Digitalisierung haben – Freunde, Klasse, Verein oder Familie.</p>
      <div className="mt-4 flex flex-col gap-3 sm:flex-row">
        <label htmlFor={`${id}-link`} className="sr-only">Dein Einladungslink</label>
        <input
          ref={inputRef}
          id={`${id}-link`}
          readOnly
          value={link}
          onFocus={event => event.currentTarget.select()}
          className="min-w-0 flex-1 rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 font-mono text-base text-slate-200 focus-visible:outline-2 focus-visible:outline-emerald-400 sm:text-sm"
        />
        <div className="grid grid-cols-2 gap-3 sm:flex">
          <button type="button" onClick={copy} className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-emerald-500 px-4 py-3 text-sm font-bold text-slate-950 transition-colors hover:bg-emerald-400">
            {copyState === "copied" ? <Check className="size-4" aria-hidden="true" /> : <Copy className="size-4" aria-hidden="true" />}
            {copyState === "copied" ? "Kopiert" : "Kopieren"}
          </button>
          <a
            href={`https://wa.me/?text=${encodeURIComponent(shareText)}`}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl border border-emerald-500/40 px-4 py-3 text-sm font-semibold text-emerald-200 transition-colors hover:bg-emerald-500/10"
          >
            <MessageCircle className="size-4" aria-hidden="true" /> WhatsApp
          </a>
        </div>
      </div>
      <p role="status" className="mt-2 min-h-5 text-xs text-emerald-300">
        {copyState === "copied" ? "Der Link ist in der Zwischenablage." : copyState === "manual" ? "Der Link ist markiert – bitte kopiere ihn von Hand." : ""}
      </p>
      <p className="mt-1 text-sm font-medium text-slate-200">{counterText(referredCount)}</p>
    </section>
  );
}
