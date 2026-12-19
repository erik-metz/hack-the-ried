"use client";

import type { HackathonRegistrationItem } from "@/lib/adminQuest";
import { Download, RefreshCw, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { downloadCsv, formatBerlin } from "./adminDownload";

const DAY_LABELS: Record<string, string> = { "18": "18.02.", "19": "19.02.", both: "beide Tage" };
const TEAM_LABELS: Record<string, string> = { has_team: "hat Team", looking: "sucht Team", solo: "allein" };

export default function HackathonAdminPanel() {
  const [revision, setRevision] = useState(0);
  const [data, setData] = useState<{ items: HackathonRegistrationItem[]; fetched_at: string } | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/admin/hackathon", { cache: "no-store", signal: controller.signal })
      .then(async response => {
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.error || "Die Anmeldungen konnten nicht geladen werden.");
        setData(body);
        setError("");
      })
      .catch(err => { if (!controller.signal.aborted) setError(err.message); });
    return () => controller.abort();
  }, [revision]);

  async function exportCsv() {
    setBusy(true);
    setMessage("");
    try {
      await downloadCsv("/api/admin/hackathon?format=csv", "hacktheried-hackathon-anmeldungen.csv");
      setMessage("Die Anmeldungen wurden heruntergeladen.");
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Download fehlgeschlagen.");
    } finally {
      setBusy(false);
    }
  }

  async function remove(email: string) {
    if (!window.confirm(`Hackathon-Anmeldung von ${email} endgültig löschen?`)) return;
    setBusy(true);
    setMessage("");
    try {
      const response = await fetch("/api/admin/hackathon", { method: "DELETE", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email }) });
      if (!response.ok) throw new Error("Die Anmeldung konnte nicht gelöscht werden.");
      setMessage(`Die Anmeldung von ${email} wurde gelöscht.`);
      setRevision(value => value + 1);
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Löschen fehlgeschlagen.");
    } finally {
      setBusy(false);
    }
  }

  const items = data?.items ?? [];
  const count = (days: string) => items.filter(item => item.days === days || item.days === "both").length;

  return (
    <section aria-labelledby="hackathon-admin-title" className="min-w-0">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 id="hackathon-admin-title" className="font-semibold text-slate-100">Hackathon-Anmeldungen</h2>
            <p className="mt-1 text-sm text-slate-400">18.–19. Februar 2027 im KAMÜ.</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button type="button" onClick={() => setRevision(value => value + 1)} className="inline-flex items-center gap-2 rounded-xl border border-slate-700 px-3 py-2.5 text-sm text-slate-200"><RefreshCw className="size-4" aria-hidden="true" /> Neu laden</button>
            <button type="button" onClick={exportCsv} disabled={busy} className="inline-flex items-center justify-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"><Download className="size-4" aria-hidden="true" /> CSV herunterladen</button>
          </div>
        </div>
        {message && <p role="status" className="mt-3 text-sm text-emerald-300">{message}</p>}
        {error && <p role="alert" className="mt-4 text-sm text-rose-300">{error}</p>}
        {!data && !error && <p role="status" className="mt-4 text-sm text-slate-400">Anmeldungen werden geladen …</p>}
        {data && <>
          <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
            {[["Anmeldungen", items.length], ["Am 18.02.", count("18")], ["Am 19.02.", count("19")], ["Unter 18", items.filter(item => item.age < 18).length], ["Suchen ein Team", items.filter(item => item.team_status === "looking").length]].map(([label, value]) => <div key={label} className="rounded-xl bg-slate-950/60 p-3 sm:p-4"><p className="text-xs text-slate-400">{label}</p><p className="mt-1 text-2xl font-bold text-slate-100 sm:text-3xl">{value}</p></div>)}
          </div>
          <div className="mt-5 max-h-[32rem] overflow-auto rounded-xl border border-slate-800">
            <table className="w-full text-left text-sm">
              <caption className="sr-only">Hackathon-Anmeldungen, Zeitangaben in Europe/Berlin</caption>
              <thead className="bg-slate-950 text-slate-400"><tr>{["Name", "E-Mail", "Alter", "Schule/Organisation", "Essen/Allergien", "Teilnahme", "Team", "Eltern", "Angemeldet", ""].map(title => <th key={title} scope="col" className="whitespace-nowrap p-3">{title}</th>)}</tr></thead>
              <tbody className="divide-y divide-slate-800">
                {[...items].sort((a, b) => Date.parse(b.created_at) - Date.parse(a.created_at)).map(item => <tr key={item.email}>
                  <td className="min-w-32 p-3 text-slate-100">{item.name}</td>
                  <td className="break-all p-3 text-slate-300">{item.email}</td>
                  <td className="p-3 tabular-nums">{item.age}</td>
                  <td className="min-w-32 p-3 text-slate-300">{item.school || "—"}</td>
                  <td className="min-w-40 p-3 text-slate-300">{item.diet || "—"}</td>
                  <td className="whitespace-nowrap p-3">{DAY_LABELS[item.days] ?? item.days}</td>
                  <td className="min-w-28 p-3 text-slate-300">{item.team_status ? TEAM_LABELS[item.team_status] ?? item.team_status : "—"}{item.team_name && <span className="block text-xs text-emerald-300">{item.team_name}</span>}</td>
                  <td className="p-3">{item.age < 18 ? (item.parent_consent ? "ja" : "fehlt") : "—"}</td>
                  <td className="whitespace-nowrap p-3 text-slate-400">{formatBerlin(item.created_at)}</td>
                  <td className="p-3"><button type="button" onClick={() => remove(item.email)} disabled={busy} aria-label={`Anmeldung von ${item.email} löschen`} className="inline-flex items-center rounded-lg border border-rose-500/30 p-2 text-rose-300 hover:bg-rose-500/10 disabled:opacity-50"><Trash2 className="size-4" aria-hidden="true" /></button></td>
                </tr>)}
                {items.length === 0 && <tr><td colSpan={10} className="p-6 text-center text-slate-400">Noch keine Anmeldungen.</td></tr>}
              </tbody>
            </table>
          </div>
          <p className="mt-2 text-xs text-slate-500">Datenstand: {formatBerlin(data.fetched_at)}</p>
        </>}
      </div>
    </section>
  );
}
