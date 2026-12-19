"use client";

import type { QuestMailCampaign, QuestMailMode, QuestMailOverview, QuestMailPreview } from "@/lib/adminQuest";
import { Eye, Loader2, RefreshCw, Send } from "lucide-react";
import { useEffect, useId, useState } from "react";
import { formatBerlin } from "./adminDownload";

const MODES: { value: QuestMailMode; label: string; hint: string }[] = [
  { value: "off", label: "Aus", hint: "Es werden keine Mails bestimmt oder versendet." },
  { value: "dry-run", label: "Probelauf", hint: "Fällige Mails werden bestimmt und protokolliert, aber nicht versendet." },
  { value: "live", label: "Live", hint: "Fällige Mails gehen beim nächsten stündlichen Lauf wirklich raus." },
];

const STATUS_STYLES: Record<QuestMailCampaign["status"], { label: string; className: string }> = {
  upcoming: { label: "geplant", className: "border-slate-600 text-slate-300" },
  due: { label: "fällig", className: "border-amber-400/60 bg-amber-400/10 text-amber-200" },
  done: { label: "versendet", className: "border-emerald-500/50 bg-emerald-500/10 text-emerald-300" },
  expired: { label: "verfallen", className: "border-rose-500/40 text-rose-300" },
};

const RECENT_STATUS: Record<string, string> = {
  sent: "text-emerald-300",
  sending: "text-amber-200",
  failed: "text-rose-300",
  skipped_cap: "text-slate-400",
};

function Flag({ ok, label }: { ok: boolean; label: string }) {
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold ${ok ? "border-emerald-500/40 text-emerald-300" : "border-rose-500/40 text-rose-300"}`}>
      <span className={`size-1.5 rounded-full ${ok ? "bg-emerald-400" : "bg-rose-400"}`} aria-hidden="true" />
      {label}: {ok ? "konfiguriert" : "fehlt"}
    </span>
  );
}

export default function QuestMailAdminPanel() {
  const id = useId();
  const [revision, setRevision] = useState(0);
  const [data, setData] = useState<(QuestMailOverview & { fetched_at: string }) | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [previewKey, setPreviewKey] = useState("");
  const [previewSegment, setPreviewSegment] = useState("");
  const [preview, setPreview] = useState<{ data: QuestMailPreview | null; error: string; loading: boolean } | null>(null);
  const [previewView, setPreviewView] = useState<"html" | "text">("html");
  const [testTo, setTestTo] = useState("");
  const [testState, setTestState] = useState<{ busy: boolean; message: string; ok: boolean }>({ busy: false, message: "", ok: true });

  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/admin/quest/mail/overview", { cache: "no-store", signal: controller.signal })
      .then(async response => {
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.error || "Die E-Mail-Übersicht konnte nicht geladen werden.");
        setData(body);
        setError("");
      })
      .catch(err => { if (!controller.signal.aborted) setError(err.message); });
    return () => controller.abort();
  }, [revision]);

  async function changeMode(mode: QuestMailMode) {
    if (!data || mode === data.mode) return;
    if (mode === "live") {
      const warning = data.api_key_configured
        ? "Live-Versand einschalten?\n\nAb dem nächsten stündlichen Lauf gehen echte E-Mails an alle fälligen Teilnehmenden."
        : "Live-Versand einschalten?\n\nAchtung: RESEND_API_KEY ist nicht konfiguriert – bis dahin verhält sich „Live“ wie ein Probelauf.";
      if (!window.confirm(warning)) return;
    }
    setBusy(true);
    setMessage("");
    try {
      const response = await fetch("/api/admin/quest/mail/mode", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mode }) });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.error || "Der Versandmodus konnte nicht geändert werden.");
      setMessage(`Versandmodus: ${MODES.find(item => item.value === mode)?.label}.`);
      setRevision(value => value + 1);
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Ändern fehlgeschlagen.");
    } finally {
      setBusy(false);
    }
  }

  async function loadPreview(key = previewKey, segment = previewSegment) {
    if (!key) return;
    setPreviewKey(key);
    setPreviewSegment(segment);
    setPreview({ data: null, error: "", loading: true });
    try {
      const query = new URLSearchParams({ key });
      if (segment) query.set("segment", segment);
      const response = await fetch(`/api/admin/quest/mail/preview?${query}`, { cache: "no-store" });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.error || "Die Vorschau konnte nicht geladen werden.");
      setPreview({ data: body, error: "", loading: false });
    } catch (err) {
      setPreview({ data: null, error: err instanceof Error ? err.message : "Vorschau fehlgeschlagen.", loading: false });
    }
  }

  async function sendTest(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!previewKey) return setTestState({ busy: false, message: "Bitte zuerst eine Kampagne wählen.", ok: false });
    setTestState({ busy: true, message: "", ok: true });
    try {
      const response = await fetch("/api/admin/quest/mail/test", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ key: previewKey, segment: previewSegment || null, to: testTo }),
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.error || "Die Testmail konnte nicht gesendet werden.");
      setTestState({ busy: false, message: `Testmail „${previewKey}${previewSegment ? ` / ${previewSegment}` : ""}“ an ${testTo} gesendet.`, ok: true });
    } catch (err) {
      setTestState({ busy: false, message: err instanceof Error ? err.message : "Senden fehlgeschlagen.", ok: false });
    }
  }

  const campaigns = data?.campaigns ?? [];
  const triggered = data?.triggered ?? [];
  const knownKeys = [...campaigns.map(item => item.key), ...triggered.map(item => item.key)];
  const segmentOptions = campaigns.find(item => item.key === previewKey)?.segments.map(item => item.segment) ?? [];
  const currentMode = MODES.find(item => item.value === data?.mode);

  return (
    <section aria-labelledby={`${id}-title`} className="min-w-0 space-y-6">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 id={`${id}-title`} className="font-semibold text-slate-100">Quest-E-Mails</h2>
            <p className="mt-1 text-sm text-slate-400">Versand über Resend, stündlicher Lauf auf dem VPS. Höchstens eine Mail je Person in fünf Tagen.</p>
          </div>
          <button type="button" onClick={() => setRevision(value => value + 1)} className="inline-flex items-center justify-center gap-2 self-start rounded-xl border border-slate-700 px-3 py-2.5 text-sm text-slate-200"><RefreshCw className="size-4" aria-hidden="true" /> Neu laden</button>
        </div>
        {error && <p role="alert" className="mt-4 text-sm text-rose-300">{error}</p>}
        {!data && !error && <p role="status" className="mt-4 text-sm text-slate-400">Übersicht wird geladen …</p>}
        {data && <>
          <fieldset className="mt-5" disabled={busy}>
            <legend className="mb-2 text-sm font-semibold text-slate-300">Versandmodus</legend>
            <div className="grid grid-cols-3 gap-2 rounded-xl border border-slate-800 bg-slate-950/60 p-1.5 sm:inline-grid">
              {MODES.map(mode => (
                <button
                  key={mode.value}
                  type="button"
                  aria-pressed={data.mode === mode.value}
                  onClick={() => changeMode(mode.value)}
                  className={`min-h-11 rounded-lg px-4 py-2 text-sm font-semibold transition-colors disabled:opacity-60 ${data.mode === mode.value ? (mode.value === "live" ? "bg-rose-500 text-white" : "bg-emerald-400 text-slate-950") : "text-slate-300 hover:bg-slate-800"}`}
                >
                  {mode.label}
                </button>
              ))}
            </div>
            {currentMode && <p className="mt-2 text-sm text-slate-400">{currentMode.hint}</p>}
          </fieldset>
          {data.mode === "live" && !data.api_key_configured && <p role="alert" className="mt-3 rounded-xl border border-amber-500/30 bg-amber-500/10 p-3 text-sm text-amber-200">RESEND_API_KEY fehlt: „Live“ verhält sich wie ein Probelauf.</p>}
          <div className="mt-4 flex flex-wrap gap-2">
            <Flag ok={data.api_key_configured} label="API-Key" />
            <Flag ok={data.webhook_configured} label="Webhook" />
          </div>
          {message && <p role="status" className="mt-3 text-sm text-emerald-300">{message}</p>}
        </>}
      </div>

      {data && <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
        <h3 className="font-semibold text-slate-100">Kampagnen</h3>
        <p className="mt-1 text-sm text-slate-400">Termine in deutscher Zeit; eine Wochenmail ist 12 Stunden lang fällig und verfällt danach. Segment antippen für die Vorschau.</p>
        <ul className="mt-4 divide-y divide-slate-800 rounded-xl border border-slate-800">
          {campaigns.map(campaign => {
            const status = STATUS_STYLES[campaign.status] ?? STATUS_STYLES.upcoming;
            return (
              <li key={campaign.key} className="space-y-2 p-3 sm:p-4">
                <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
                  <span className="min-w-0 flex-1 font-medium text-slate-100">{campaign.title} <span className="font-mono text-xs text-slate-500">{campaign.key}</span></span>
                  <span className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${status.className}`}>{status.label}</span>
                </div>
                <p className="text-sm text-slate-400">{formatBerlin(campaign.send_at)} · gesendet {campaign.sent} · fehlgeschlagen {campaign.failed} · übersprungen {campaign.skipped}</p>
                <div className="flex flex-wrap gap-2">
                  {campaign.segments.map(item => (
                    <button
                      key={item.segment}
                      type="button"
                      onClick={() => loadPreview(campaign.key, item.segment)}
                      className={`inline-flex min-h-9 items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs ${previewKey === campaign.key && previewSegment === item.segment ? "border-emerald-400 bg-emerald-500/10 text-emerald-200" : "border-slate-700 text-slate-300 hover:border-slate-500"}`}
                    >
                      <Eye className="size-3.5" aria-hidden="true" /> {item.segment}: <span className="font-semibold tabular-nums">{item.count}</span>
                    </button>
                  ))}
                  {campaign.segments.length === 0 && <button type="button" onClick={() => loadPreview(campaign.key, "")} className="inline-flex min-h-9 items-center gap-1.5 rounded-lg border border-slate-700 px-2.5 py-1 text-xs text-slate-300 hover:border-slate-500"><Eye className="size-3.5" aria-hidden="true" /> Vorschau</button>}
                </div>
              </li>
            );
          })}
          {campaigns.length === 0 && <li className="p-6 text-center text-sm text-slate-400">Keine Kampagnen.</li>}
        </ul>
        {triggered.length > 0 && <>
          <h4 className="mt-5 text-sm font-semibold text-slate-300">Ausgelöste Mails</h4>
          <div className="mt-2 flex flex-wrap gap-2">
            {triggered.map(item => (
              <button key={item.key} type="button" onClick={() => loadPreview(item.key, "")} className="inline-flex min-h-9 items-center gap-1.5 rounded-lg border border-slate-700 px-2.5 py-1 text-xs text-slate-300 hover:border-slate-500">
                <Eye className="size-3.5" aria-hidden="true" /> <span className="font-mono">{item.key}</span>: <span className="font-semibold tabular-nums">{item.sent_total}</span> gesendet
              </button>
            ))}
          </div>
        </>}
      </div>}

      {data && <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
        <h3 className="font-semibold text-slate-100">Vorschau und Testmail</h3>
        <p className="mt-1 text-sm text-slate-400">Mit Beispieldaten. Ausgelöste Mails einzeln, z. B. <span className="font-mono">help-q3</span> oder <span className="font-mono">comeback-1</span>.</p>
        <form onSubmit={event => { event.preventDefault(); loadPreview(); }} className="mt-4 grid gap-3 sm:grid-cols-[1fr_1fr_auto] sm:items-end">
          <label className="grid gap-1 text-xs text-slate-400">Kampagne
            <input list={`${id}-keys`} value={previewKey} onChange={event => setPreviewKey(event.target.value.trim())} required pattern="[a-z0-9][a-z0-9_\-]{0,63}" placeholder="z. B. w1-share" className="rounded-xl border border-slate-700 bg-slate-950 p-2.5 font-mono text-base text-slate-100 sm:text-sm" />
          </label>
          <label className="grid gap-1 text-xs text-slate-400">Segment
            <input list={`${id}-segments`} value={previewSegment} onChange={event => setPreviewSegment(event.target.value.trim())} pattern="[a-z0-9][a-z0-9_\-]{0,47}" placeholder="optional" className="rounded-xl border border-slate-700 bg-slate-950 p-2.5 font-mono text-base text-slate-100 sm:text-sm" />
          </label>
          <button type="submit" className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl border border-slate-700 px-4 py-2.5 text-sm text-slate-200 hover:border-slate-500"><Eye className="size-4" aria-hidden="true" /> Vorschau</button>
          <datalist id={`${id}-keys`}>{knownKeys.map(key => <option key={key} value={key} />)}</datalist>
          <datalist id={`${id}-segments`}>{segmentOptions.map(segment => <option key={segment} value={segment} />)}</datalist>
        </form>

        {preview?.loading && <p role="status" className="mt-4 text-sm text-slate-400">Vorschau wird geladen …</p>}
        {preview?.error && <p role="alert" className="mt-4 text-sm text-rose-300">{preview.error}</p>}
        {preview?.data && <div className="mt-4 space-y-3">
          <p className="break-words text-sm"><span className="text-slate-400">Betreff: </span><span className="font-semibold text-slate-100">{preview.data.subject}</span></p>
          <div className="inline-flex rounded-lg border border-slate-800 p-1 text-xs">
            {(["html", "text"] as const).map(view => <button key={view} type="button" aria-pressed={previewView === view} onClick={() => setPreviewView(view)} className={`rounded-md px-3 py-1.5 font-semibold ${previewView === view ? "bg-slate-700 text-white" : "text-slate-400"}`}>{view === "html" ? "HTML" : "Text"}</button>)}
          </div>
          {previewView === "html"
            // Empty sandbox: no scripts, no same-origin access, no top navigation.
            ? <iframe title={`Vorschau ${previewKey}`} sandbox="" referrerPolicy="no-referrer" srcDoc={preview.data.html} className="h-[36rem] w-full rounded-xl border border-slate-800 bg-white" />
            : <pre className="max-h-[36rem] overflow-auto whitespace-pre-wrap break-words rounded-xl border border-slate-800 bg-slate-950 p-4 text-sm text-slate-200">{preview.data.text}</pre>}
        </div>}

        <form onSubmit={sendTest} className="mt-5 grid gap-3 border-t border-slate-800 pt-5 sm:grid-cols-[1fr_auto] sm:items-end">
          <label className="grid gap-1 text-xs text-slate-400">Testmail an ({previewKey ? `${previewKey}${previewSegment ? ` / ${previewSegment}` : ""}` : "erst Kampagne wählen"}, Betreff mit „[TEST]“)
            <input type="email" required maxLength={254} inputMode="email" autoComplete="email" value={testTo} onChange={event => setTestTo(event.target.value)} placeholder="adresse@example.de" className="rounded-xl border border-slate-700 bg-slate-950 p-2.5 text-base text-slate-100 sm:text-sm" />
          </label>
          <button type="submit" disabled={testState.busy || !previewKey} className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-slate-950 hover:bg-emerald-400 disabled:opacity-50">
            {testState.busy ? <Loader2 className="size-4 animate-spin" aria-hidden="true" /> : <Send className="size-4" aria-hidden="true" />} Testmail senden
          </button>
          {testState.message && <p role={testState.ok ? "status" : "alert"} className={`text-sm sm:col-span-2 ${testState.ok ? "text-emerald-300" : "text-rose-300"}`}>{testState.message}</p>}
        </form>
      </div>}

      {data && <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
        <h3 className="font-semibold text-slate-100">Letzte Versendungen</h3>
        <div className="mt-4 max-h-[28rem] overflow-auto rounded-xl border border-slate-800">
          <table className="w-full text-left text-sm">
            <caption className="sr-only">Letzte 50 Versendungen, Zeitangaben in Europe/Berlin</caption>
            <thead className="bg-slate-950 text-slate-400"><tr>{["E-Mail", "Mail", "Segment", "Status", "Zeit"].map(title => <th key={title} scope="col" className="whitespace-nowrap p-3">{title}</th>)}</tr></thead>
            <tbody className="divide-y divide-slate-800">
              {data.recent.map((item, index) => <tr key={`${item.email}-${item.mail_key}-${index}`}>
                <td className="break-all p-3 text-slate-200">{item.email}</td>
                <td className="whitespace-nowrap p-3 font-mono text-xs text-slate-300">{item.mail_key}</td>
                <td className="whitespace-nowrap p-3 font-mono text-xs text-slate-400">{item.segment || "—"}</td>
                <td className={`whitespace-nowrap p-3 font-semibold ${RECENT_STATUS[item.status] ?? "text-slate-300"}`}>{item.status}</td>
                <td className="whitespace-nowrap p-3 text-slate-400">{formatBerlin(item.created_at)}</td>
              </tr>)}
              {data.recent.length === 0 && <tr><td colSpan={5} className="p-6 text-center text-slate-400">Noch keine Versendungen.</td></tr>}
            </tbody>
          </table>
        </div>
        <p className="mt-2 text-xs text-slate-500">Datenstand: {formatBerlin(data.fetched_at)}</p>
      </div>}
    </section>
  );
}
