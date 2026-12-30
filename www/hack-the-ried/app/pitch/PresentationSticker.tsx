import Image from "next/image";
import { ArrowUpRight } from "lucide-react";
import type { PitchLanguage } from "@/lib/pitchData";

const UI = {
  de: { label: "HackTheRied entdecken – QR-Code scannen oder Startseite öffnen (neuer Tab)", qr: "QR-Code zur HackTheRied-Startseite", cta: "Scannen & entdecken" },
  en: { label: "Discover HackTheRied – scan the QR code or open the home page (new tab)", qr: "QR code for the HackTheRied home page", cta: "Scan & discover" },
} satisfies Record<PitchLanguage, Record<string, string>>;

/** Shared presentation QR, assigned to code 3 in the branding portal. Keeps the referrer so clicks are not counted as camera scans. */
export default function PresentationSticker({ compact = false, language = "de" }: { compact?: boolean; language?: PitchLanguage }) {
  const t = UI[language];
  return <a
    href="https://hack-the-ried.de/qr/3"
    target="_blank"
    rel="nofollow"
    aria-label={t.label}
    className={`group block w-full rounded-3xl border border-emerald-300/25 bg-slate-900 p-5 transition hover:border-emerald-300 focus-visible:outline-4 focus-visible:outline-offset-4 focus-visible:outline-emerald-300 ${compact ? "max-w-60" : "max-w-72"}`}
  >
    <Image src="/brand/logos/geometric-ox-dark-round.png" alt="HackTheRied-Logo" width={96} height={96} className={`mx-auto ${compact ? "h-20 w-20" : "h-24 w-24"}`} />
    <div className="mx-auto mt-3 w-fit overflow-hidden rounded-xl bg-white">
      <Image src="/brand/qr/3.png" alt={t.qr} width={192} height={192} unoptimized className={compact ? "h-36 w-36" : "h-44 w-44"} />
    </div>
    <div className="mt-5 flex items-center justify-between gap-2"><span className={`font-semibold text-emerald-300 ${compact ? "text-sm" : "text-lg"}`}>{t.cta}</span><ArrowUpRight className="h-5 w-5 text-emerald-300" aria-hidden="true" /></div>
    <p className="mt-1 text-xs text-slate-400">hack-the-ried.de</p>
  </a>;
}
