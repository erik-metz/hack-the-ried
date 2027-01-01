"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, ChevronLeft, ChevronRight, Download, Maximize2 } from "lucide-react";
import { KAPITEL, SEITEN, type KapitelId } from "@/lib/aufbauData";
import AufbauSeite from "./AufbauSeite";

const LETZTE = SEITEN.length - 1;
const ANFANG = (Object.keys(KAPITEL) as KapitelId[]).map((id) => ({ id, index: SEITEN.findIndex((s) => s.kapitel === id) }));

export default function AufbauClient() {
  const [index, setIndex] = useState(0);
  const gehe = useCallback((ziel: number) => {
    const neu = Math.max(0, Math.min(LETZTE, ziel));
    setIndex(neu);
    window.history.replaceState(null, "", `#${neu + 1}`);
  }, []);
  const vollbild = useCallback(() => { if (document.fullscreenElement) void document.exitFullscreen(); else void document.documentElement.requestFullscreen?.(); }, []);
  useEffect(() => {
    // Seite aus der Adresse übernehmen, damit ein Neuladen nicht von vorn beginnt.
    const lies = () => { const n = Number(window.location.hash.slice(1)); if (Number.isInteger(n) && n >= 1 && n <= SEITEN.length) setIndex(n - 1); };
    const start = requestAnimationFrame(lies);
    window.addEventListener("hashchange", lies);
    return () => { cancelAnimationFrame(start); window.removeEventListener("hashchange", lies); };
  }, []);
  useEffect(() => {
    const taste = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      const aufKnopf = e.target instanceof HTMLElement && ["BUTTON", "A"].includes(e.target.tagName);
      if (["ArrowRight", "PageDown"].includes(e.key) || (e.key === " " && !aufKnopf)) { e.preventDefault(); gehe(index + 1); }
      else if (["ArrowLeft", "PageUp"].includes(e.key)) { e.preventDefault(); gehe(index - 1); }
      else if (e.key.toLowerCase() === "f") vollbild();
      else if (e.key === "Home") gehe(0);
      else if (e.key === "End") gehe(LETZTE);
    };
    window.addEventListener("keydown", taste);
    return () => window.removeEventListener("keydown", taste);
  }, [gehe, index, vollbild]);
  const seite = SEITEN[index];
  return <div className="flex h-dvh flex-col bg-slate-950 text-slate-100">
    <header className="flex items-center gap-3 border-b border-slate-800 px-3 py-2">
      <Link href="/sensor-bauen" aria-label="Zurück zur Sensorseite" className="rounded-lg border border-slate-700 p-2"><ArrowLeft className="h-4 w-4" /></Link>
      <h1 className="truncate text-sm font-semibold">Aufbauanleitung<span className="hidden sm:inline"> Sensorbox</span></h1>
      <nav aria-label="Kapitel" className="hidden flex-1 justify-center gap-1 lg:flex">{ANFANG.map(({ id, index: ziel }) => <button key={id} type="button" onClick={() => gehe(ziel)} aria-current={seite.kapitel === id ? "step" : undefined}
        className="rounded-full px-3 py-1 text-xs font-semibold text-white" style={{ background: seite.kapitel === id ? KAPITEL[id].farbe : "#1e293b" }}>{KAPITEL[id].name}</button>)}</nav>
      <div className="ml-auto flex gap-2">
        <a href="/sensor-bauen/HackTheRied-Sensorbox-Aufbauanleitung.pdf" className="flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-2 text-xs"><Download className="h-4 w-4" />PDF</a>
        <button type="button" onClick={vollbild} aria-label="Vollbild umschalten" className="hidden rounded-lg border border-slate-700 p-2 sm:block"><Maximize2 className="h-4 w-4" /></button>
      </div>
    </header>
    <main className="flex min-h-0 flex-1 flex-col items-center justify-center gap-4 overflow-y-auto p-2 sm:p-4" style={{ containerType: "size" }}>
      <div key={index} className="w-[min(100cqw,calc(100cqh*297/210))] shrink-0 overflow-hidden rounded-lg"><AufbauSeite index={index} eager /></div>
      <div className="w-full px-2 sm:hidden"><p className="text-lg font-bold">{seite.titel}</p>{seite.hinweise?.map((h) => <p key={h.text} className="mt-2 text-base text-slate-300">{h.art === "offen" && "Noch offen: "}{h.text}</p>)}</div>
    </main>
    <footer className="flex items-center gap-3 border-t border-slate-800 px-3 py-2">
      <button type="button" onClick={() => gehe(index - 1)} disabled={index === 0} className="flex items-center gap-1 rounded-lg border border-slate-700 px-4 py-3 text-sm disabled:opacity-40"><ChevronLeft className="h-4 w-4" />Zurück</button>
      <div className="flex-1 text-center"><div className="h-1.5 rounded bg-slate-800"><div className="h-1.5 rounded" style={{ width: `${(index + 1) / SEITEN.length * 100}%`, background: "#ff7a00" }} /></div><p className="mt-1 text-xs text-slate-400" aria-live="polite">Seite {index + 1} von {SEITEN.length}</p></div>
      <button type="button" onClick={() => gehe(index + 1)} disabled={index === LETZTE} className="flex items-center gap-1 rounded-lg bg-emerald-500 px-4 py-3 text-sm font-semibold text-slate-950 disabled:opacity-40">Weiter<ChevronRight className="h-4 w-4" /></button>
    </footer>
  </div>;
}
