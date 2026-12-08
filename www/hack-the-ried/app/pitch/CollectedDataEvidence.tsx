"use client";

import { useEffect, useState } from "react";
import { TrainFront, Bike, BusFront, Ship, PanelTopClose, RefreshCw } from "lucide-react";
import type { PitchWindowResult } from "@/lib/pitchWindow";
import type { PitchLanguage } from "@/lib/pitchData";

const UI = {
  de: {
    locale: "de-DE", bus: "Busse unterwegs", train: "Züge unterwegs", ship: "Schiffe auf dem Rhein",
    region: "Bewegung im Ried seit Vortragsbeginn", unavailable: "Aktivitätsdaten derzeit nicht verfügbar", loading: "Bewegung im Ried wird abgefragt …", retry: "Erneut laden",
    crossings: "Bahnübergänge", opened: "geöffnet", closed: "geschlossen", crossingsSince: "Seit Vortragsbeginn · modelliert", partial: " · Teilzeitraum", crossingsMissing: "Historie momentan nicht verfügbar",
    bikesHint: "Aus Änderungen der Stationsbestände abgeleitet. Gleichzeitige Fahrten können unentdeckt bleiben; Umverteilungen können ebenfalls enthalten sein.",
    bikes: "Leihräder", removed: "entnommen", returned: "zurückgestellt", bikesSince: "Seit Vortragsbeginn · aus Stationsbeständen abgeleitet", bikesMissing: "Stationshistorie momentan nicht verfügbar",
    sourceMissing: "Quelle momentan nicht verfügbar", shipNote: "Aktuell in Fahrt · AIS-Positionen", scheduled: "Aktuell im Ried · {n} laut Fahrplan", moving: "Aktuell in Fahrt · erfasste Positionen",
    started: "Vortragsbeginn", checked: "Stand", refresh: "Aktivitätsdaten aktualisieren",
  },
  en: {
    locale: "en-GB", bus: "Buses on the move", train: "Trains on the move", ship: "Ships on the Rhine",
    region: "Movement in the Ried since the talk began", unavailable: "Activity data currently unavailable", loading: "Fetching movement in the Ried …", retry: "Try again",
    crossings: "Level crossings", opened: "opened", closed: "closed", crossingsSince: "Since the talk began · modelled", partial: " · partial period", crossingsMissing: "History currently unavailable",
    bikesHint: "Derived from changes in station stock. Simultaneous rides may go undetected; redistribution may also be included.",
    bikes: "Rental bikes", removed: "taken", returned: "returned", bikesSince: "Since the talk began · derived from station stock", bikesMissing: "Station history currently unavailable",
    sourceMissing: "Source currently unavailable", shipNote: "Currently under way · AIS positions", scheduled: "Currently in the Ried · {n} per timetable", moving: "Currently under way · recorded positions",
    started: "Talk began", checked: "Updated", refresh: "Refresh activity data",
  },
} satisfies Record<PitchLanguage, Record<string, string>>;

function time(value: string, locale: string) { return new Date(value).toLocaleTimeString(locale, { timeZone: "Europe/Berlin", hour: "2-digit", minute: "2-digit" }); }
function number(value: number | null | undefined, locale: string) { return value == null ? "—" : value.toLocaleString(locale); }

export default function CollectedDataEvidence({ startedAt, language = "de" }: { startedAt: number; language?: PitchLanguage }) {
  const t = UI[language];
  const [data, setData] = useState<PitchWindowResult | null>(null);
  const [error, setError] = useState(false);
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    async function load() {
      try {
        const params = new URLSearchParams({ start: new Date(startedAt).toISOString() });
        const response = await fetch(`/api/pitch-window?${params}`, { cache: "no-store", signal: controller.signal });
        if (!response.ok) throw new Error("Unavailable");
        const next: PitchWindowResult = await response.json();
        if (!controller.signal.aborted) { setData(next); setError(false); }
      } catch {
        if (!controller.signal.aborted) { setData(null); setError(true); }
      }
      if (!controller.signal.aborted) timer = setTimeout(load, 30000);
    }
    void load();
    return () => { controller.abort(); clearTimeout(timer); };
  }, [startedAt, revision]);
  const crossings = data?.crossings;
  const bikes = data?.bikes;
  const traffic = [
    { id: "bus" as const, title: t.bus, icon: BusFront, color: "text-sky-400", background: "bg-sky-400/10" },
    { id: "train" as const, title: t.train, icon: TrainFront, color: "text-violet-400", background: "bg-violet-400/10" },
    { id: "ship" as const, title: t.ship, icon: Ship, color: "text-amber-400", background: "bg-amber-400/10" },
  ];
  return <section className="space-y-4" aria-label={t.region} aria-live="polite">
    {!data ? <div className="py-8 text-xl text-slate-300">
      <p>{error ? t.unavailable : t.loading}</p>
      {error && <button type="button" onClick={() => setRevision((value) => value + 1)} className="mt-4 rounded-lg border border-slate-600 px-3 py-2 text-sm">{t.retry}</button>}
    </div> : <>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-6">
        <article className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5 lg:col-span-3">
          <div className="flex items-center justify-between gap-3"><h3 className="text-xl font-semibold">{t.crossings}</h3><span className="rounded-xl bg-orange-400/10 p-2 text-orange-400"><PanelTopClose className="h-7 w-7" aria-hidden="true" /></span></div>
          <div className="mt-3 grid grid-cols-2 gap-4"><div><p className="text-5xl font-bold text-emerald-400">{number(crossings?.available ? crossings.opened : null, t.locale)}</p><p className="mt-1 text-lg text-slate-300">{t.opened}</p></div><div><p className="text-5xl font-bold text-orange-400">{number(crossings?.available ? crossings.closed : null, t.locale)}</p><p className="mt-1 text-lg text-slate-300">{t.closed}</p></div></div>
          <p className="mt-3 text-sm text-slate-400">{crossings?.available ? `${t.crossingsSince}${crossings.partial ? t.partial : ""}` : t.crossingsMissing}</p>
        </article>
        <article className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5 lg:col-span-3" title={t.bikesHint}>
          <div className="flex items-center justify-between gap-3"><h3 className="text-xl font-semibold">{t.bikes}</h3><span className="rounded-xl bg-teal-400/10 p-2 text-teal-400"><Bike className="h-7 w-7" aria-hidden="true" /></span></div>
          <div className="mt-3 grid grid-cols-2 gap-4"><div><p className="text-5xl font-bold text-teal-400">{number(bikes?.available ? bikes.removed : null, t.locale)}</p><p className="mt-1 text-lg text-slate-300">{t.removed}</p></div><div><p className="text-5xl font-bold text-sky-400">{number(bikes?.available ? bikes.returned : null, t.locale)}</p><p className="mt-1 text-lg text-slate-300">{t.returned}</p></div></div>
          <p className="mt-3 text-sm text-slate-400">{bikes?.available ? `${t.bikesSince}${bikes.partial ? t.partial : ""}` : t.bikesMissing}</p>
        </article>
        {traffic.map(({ id, title, icon: Icon, color, background }) => {
          const activity = data.moving?.[id];
          return <article key={id} className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5 lg:col-span-2">
            <div className="flex items-center justify-between gap-3"><h3 className="text-lg font-semibold">{title}</h3><span className={`rounded-xl p-2 ${background} ${color}`}><Icon className="h-6 w-6" aria-hidden="true" /></span></div>
            <p className={`mt-3 text-5xl font-bold ${color}`}>{number(activity?.count, t.locale)}</p>
            <p className="mt-2 text-sm text-slate-400">{!activity?.available ? t.sourceMissing : id === "ship" ? t.shipNote : activity.estimated > 0 ? t.scheduled.replace("{n}", String(activity.estimated)) : t.moving}</p>
          </article>;
        })}
      </div>
      <div className="flex items-center justify-between text-sm text-slate-500"><p>{t.started} {time(data.startedAt, t.locale)} · {t.checked} {time(data.checkedAt, t.locale)}</p><button type="button" onClick={() => setRevision((value) => value + 1)} aria-label={t.refresh} className="rounded-lg p-2 text-slate-400 hover:bg-slate-800 hover:text-slate-100"><RefreshCw className="h-4 w-4" aria-hidden="true" /></button></div>
    </>}
  </section>;
}
