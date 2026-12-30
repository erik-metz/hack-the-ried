"use client";

import type { ClassifiedScanPage } from "@/lib/adminOverview";
import { RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";
import ActivityChart from "./ActivityChart";
import { QR_LABELS, scanActivity } from "@/lib/adminCharts";
import { SCAN_KIND_LABELS, SCAN_KINDS, sumScans, type BotCount, type DailyScan, type ScanKind } from "@/lib/qrScans";

const KIND_HINTS: Record<ScanKind, string> = {
  person: "Handy, direkt aufgerufen – wie beim Scannen mit der Kamera",
  unclear: "Am Computer oder über einen Link geöffnet – Mensch oder getarnter Bot",
  bot: "Suchmaschinen, KI-Crawler, Link-Vorschauen und Serienabrufe",
};

export default function QrScansAdminPanel({ compact = false }: { compact?: boolean }) {
  const [showList, setShowList] = useState(false);
  const [activity, setActivity] = useState<{ items: DailyScan[]; bots: BotCount[]; fetched_at: string } | null>(null);
  const [activityError, setActivityError] = useState("");
  const [qrId, setQrId] = useState("");
  const [kind, setKind] = useState<ScanKind | "">("person");
  const [days, setDays] = useState("30");
  const [cursors, setCursors] = useState<string[]>([""]);
  const [data, setData] = useState<ClassifiedScanPage | null>(null);
  const [error, setError] = useState("");
  const [revision, setRevision] = useState(0);
  const cursor = cursors[cursors.length - 1];

  const activityDays = days === "0" ? "365" : days;
  useEffect(() => {
    const controller = new AbortController();
    fetch(`/api/admin/qr-activity?days=${activityDays}`, { cache: "no-store", signal: controller.signal })
      .then(async response => {
        if (!response.ok) throw new Error("Die QR-Statistik konnte nicht geladen werden.");
        return response.json();
      })
      .then(result => { setActivity(result); setActivityError(""); })
      .catch(error => { if (!controller.signal.aborted) setActivityError(error.message); });
    return () => controller.abort();
  }, [activityDays, revision]);

  useEffect(() => {
    if (!showList || compact) return;
    const controller = new AbortController();
    const params = new URLSearchParams({ qr_id: qrId, days, kind, before: cursor });
    fetch(`/api/admin/qr-scans?${params}`, { cache: "no-store", signal: controller.signal })
      .then(async response => {
        if (!response.ok) throw new Error("Die QR-Code-Scans konnten nicht geladen werden.");
        return response.json();
      })
      .then(result => { setData(result); setError(""); })
      .catch(error => { if (!controller.signal.aborted) setError(error.message); });
    return () => controller.abort();
  }, [cursor, qrId, days, kind, revision, showList, compact]);

  function resetPage() {
    setData(null);
    setError("");
    setCursors([""]);
  }

  const totals = sumScans(activity?.items ?? [], qrId);
  const botTotals = new Map<string, number>();
  for (const bot of activity?.bots ?? []) {
    if (!qrId || bot.qr_id === qrId) botTotals.set(bot.name, (botTotals.get(bot.name) ?? 0) + bot.scans);
  }
  const bots = [...botTotals].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));

  return <section aria-labelledby="qr-scans-title" className="min-w-0">
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
      <h2 id="qr-scans-title" className="font-semibold text-slate-100">QR-Code-Scans</h2>
      <p className="mt-1 text-sm text-slate-400">Welche QR-Codes werden wirklich von Menschen gescannt – und welche Aufrufe kommen von Bots?</p>
      <div className="mt-5 flex flex-wrap items-end gap-3">
        <label className="grid min-w-0 max-w-full gap-1 text-xs text-slate-400">QR-Code
          <select value={qrId} onChange={event => { setQrId(event.target.value); resetPage(); }} className="min-w-0 max-w-full rounded-xl border border-slate-700 bg-slate-950 p-2.5 text-sm text-slate-100">
            <option value="">Alle QR-Codes</option>{Array.from({ length: 10 }, (_, i) => <option key={i + 1} value={String(i + 1)}>QR {i + 1} · {QR_LABELS[String(i + 1)] ?? "Reserve"}</option>)}
          </select>
        </label>
        <label className="grid min-w-0 max-w-full gap-1 text-xs text-slate-400">Zeitraum
          <select value={days} onChange={event => { setDays(event.target.value); setActivity(null); setActivityError(""); resetPage(); }} className="min-w-0 max-w-full rounded-xl border border-slate-700 bg-slate-950 p-2.5 text-sm text-slate-100">
            {showList && <option value="0">Alle Einzelscans</option>}<option value="30">Letzte 30 Tage</option><option value="90">Letzte 90 Tage</option><option value="365">Letzte 365 Tage</option>
          </select>
        </label>
        <button type="button" onClick={() => { resetPage(); setActivity(null); setActivityError(""); setRevision(value => value + 1); }} className="inline-flex items-center gap-2 rounded-xl border border-slate-700 px-3 py-2.5 text-sm text-slate-200"><RefreshCw className="size-4" aria-hidden="true" /> Neu laden</button>
      </div>
      {activityError && <p role="alert" className="mt-4 text-sm text-rose-300">{activityError}</p>}
      {!activity && !activityError && <p role="status" className="mt-4 text-sm text-slate-400">Statistik wird geladen…</p>}
      {activity && <>
        <div className="mt-5 grid gap-3 sm:grid-cols-3">{SCAN_KINDS.map(kind => <div key={kind} className={`rounded-xl border p-4 ${kind === "person" ? "border-emerald-500/40 bg-emerald-500/5" : "border-slate-800 bg-slate-950/50"}`}>
          <span className="text-sm text-slate-300">{SCAN_KIND_LABELS[kind]}</span>
          <span className={`block text-3xl font-bold ${kind === "person" ? "text-emerald-300" : "text-slate-200"}`}>{totals[kind].toLocaleString("de-DE")}</span>
          <span className="mt-1 block text-xs text-slate-400">{KIND_HINTS[kind]}</span>
        </div>)}</div>
        <p className="mt-2 text-xs text-slate-400">Letzte {activityDays} Tage{qrId ? ` · QR-Code ${qrId}` : " · alle QR-Codes"}. Die Zuordnung ist eine Schätzung anhand von Browserkennung und Aufrufmuster.</p>
        <ActivityChart data={scanActivity(activity.items, Number(activityDays), qrId, new Date(activity.fetched_at))} label={`Aufrufe pro Tag · letzte ${activityDays} Tage`} primaryLabel="Personen" secondaryLabel="Unklar" tertiaryLabel="Bots" stacked />
        {!qrId && <div className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-5">{Array.from({ length: 10 }, (_, index) => String(index + 1)).map(id => {
          const counts = sumScans(activity.items, id);
          return <button type="button" key={id} onClick={() => { setQrId(id); resetPage(); }} className="rounded-xl border border-slate-800 bg-slate-950/50 p-3 text-left hover:border-emerald-400"><span className="text-xs text-slate-400">QR {id}</span><span className="block truncate text-xs text-slate-400" title={QR_LABELS[id] ?? "Reserve"}>{QR_LABELS[id] ?? "Reserve"}</span><span className="mt-1 block text-lg font-semibold text-slate-100">{counts.person.toLocaleString("de-DE")} <span className="text-xs font-normal text-slate-400">Personen</span></span><span className="block text-xs text-slate-500">{counts.unclear} unklar · {counts.bot} Bots</span></button>;
        })}</div>}
        {!compact && bots.length > 0 && <details className="mt-4 rounded-xl border border-slate-800 bg-slate-950/50 p-4 text-sm">
          <summary className="cursor-pointer text-slate-300">Welche Bots waren das? ({bots.length})</summary>
          <ul className="mt-3 grid gap-x-6 gap-y-1 sm:grid-cols-2">{bots.map(([name, scans]) => <li key={name} className="flex justify-between gap-3 text-slate-400"><span className="min-w-0 break-words">{name}</span><span className="text-slate-200">{scans.toLocaleString("de-DE")}</span></li>)}</ul>
        </details>}
        <p className="mt-3 text-xs text-slate-500">Datenstand: {new Date(activity.fetched_at).toLocaleString("de-DE", { timeZone: "Europe/Berlin" })} · Tagesgrenzen in UTC; erster und heutiger Tag können unvollständig sein.</p>
      </>}
      {!compact && <button type="button" aria-expanded={showList} aria-controls="scan-details" onClick={() => { setShowList(value => !value); if (days === "0") { setDays("365"); resetPage(); } }} className="mt-5 min-h-11 rounded-xl border border-slate-700 px-4 py-2 text-sm font-semibold text-slate-200 hover:bg-slate-800">{showList ? "Einzelscans schließen" : "Einzelscans öffnen"}</button>}
      {!compact && showList && <div id="scan-details">
      <label className="mt-4 grid w-fit gap-1 text-xs text-slate-400">Einzelscans anzeigen
        <select value={kind} onChange={event => { setKind(event.target.value as ScanKind | ""); resetPage(); }} className="rounded-xl border border-slate-700 bg-slate-950 p-2.5 text-sm text-slate-100">
          {SCAN_KINDS.map(value => <option key={value} value={value}>{SCAN_KIND_LABELS[value]}</option>)}<option value="">Alle Aufrufe</option>
        </select>
      </label>
      {error && <p role="alert" className="mt-4 text-sm text-rose-300">{error}</p>}
      {!data && !error && <p role="status" className="mt-4 text-sm text-slate-400">Scans werden geladen…</p>}
      {data && <>
        <p className="mt-4 text-xs text-slate-400">Seite {cursors.length} · {data.items.length} Scans · Datenstand: {new Date(data.fetched_at).toLocaleString("de-DE", { timeZone: "Europe/Berlin" })}</p>
        <div className="mt-3 overflow-x-auto rounded-xl border border-slate-800">
          <table className="w-full text-left text-sm">
            <caption className="sr-only">Einzelne QR-Code-Scans, Zeitangaben in Europe/Berlin</caption>
            <thead className="bg-slate-950 text-slate-400"><tr>{["Gescannt am", "QR-Code", "Art", "Herkunft", "Kampagne", "Browser / Gerät"].map(title => <th scope="col" key={title} className="p-3">{title}</th>)}</tr></thead>
            <tbody className="divide-y divide-slate-800">{data.items.map(scan => <tr key={scan.id}>
              <td className="whitespace-nowrap p-3 text-slate-100"><time dateTime={scan.scanned_at}>{new Date(scan.scanned_at).toLocaleString("de-DE", { timeZone: "Europe/Berlin" })}</time></td>
              <td className="whitespace-nowrap p-3 text-emerald-300">QR-Code {scan.qr_id}</td>
              <td className="min-w-28 p-3 text-slate-300">{SCAN_KIND_LABELS[scan.kind]}{scan.bot_name && <span className="block text-xs text-slate-500">{scan.bot_name}</span>}</td>
              <td className="max-w-48 break-words p-3 text-slate-300">{scan.referrer_host || "Direkt / unbekannt"}</td>
              <td className="min-w-40 max-w-64 break-words p-3 text-xs text-slate-400">{Object.entries(scan.campaign).filter(([key]) => key !== "qr").map(([key, value]) => <div key={key}>{key}: {value}</div>) }{Object.keys(scan.campaign).filter(key => key !== "qr").length === 0 && "—"}</td>
              <td className="min-w-48 max-w-80 break-words p-3 text-xs text-slate-400">{scan.user_agent || "Unbekannt"}</td>
            </tr>)}{data.items.length === 0 && <tr><td colSpan={6} className="p-6 text-center text-slate-400">Keine Scans für diese Auswahl vorhanden.</td></tr>}</tbody>
          </table>
        </div>
      </>}
      <nav aria-label="Scan-Seiten" className="mt-4 flex justify-between gap-3">
        <button type="button" disabled={cursors.length === 1} onClick={() => { setData(null); setError(""); setCursors(values => values.slice(0, -1)); }} className="rounded-xl border border-slate-700 px-4 py-2 text-sm text-slate-200 disabled:opacity-40">Neuere Scans</button>
        <button type="button" disabled={!data?.next_cursor} onClick={() => { if (data?.next_cursor) { setCursors(values => [...values, data.next_cursor!]); setData(null); setError(""); } }} className="rounded-xl border border-slate-700 px-4 py-2 text-sm text-slate-200 disabled:opacity-40">Ältere Scans</button>
      </nav>
      </div>}
    </div>
  </section>;
}
