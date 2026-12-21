export type CouncilDocument = { title: string; kind: string; url: string };
export type AgendaItem = {
  number: string; title: string; decision: string | null; vote: string | null;
  proposal: { number: string; url: string } | null; documents: CouncilDocument[]; municipalities: string[];
};
export type CouncilSession = {
  id: string | null; body: string; date: string; start: string | null; end: string | null; place: string | null;
  status: "planned" | "scheduled" | "held"; public: boolean; url: string | null;
  documents: CouncilDocument[]; agenda: AgendaItem[];
};
export type CountyCouncilData = {
  body: string; portal_url: string; generated_at: string;
  council: { name: string; seats: number; members: { name: string; party: string | null; group: string | null; function: string | null }[] };
  sessions: CouncilSession[];
  current_proposals: { id: string; title: string; url: string; documents: CouncilDocument[]; municipalities: string[] }[];
  county_law: CouncilDocument[];
};

const day = (value: string) => new Date(`${value}T12:00:00Z`).toLocaleDateString("de-DE", { weekday: "short", day: "2-digit", month: "2-digit", year: "numeric", timeZone: "Europe/Berlin" });
const time = (value: string | null) => value ? new Date(value).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Berlin" }) + " Uhr" : null;
const link = "text-emerald-400 underline underline-offset-2 hover:text-emerald-300";

function Documents({ documents }: { documents: CouncilDocument[] }) {
  if (!documents.length) return null;
  return <ul className="flex flex-wrap gap-x-3 gap-y-1 text-xs">{documents.map(doc => <li key={doc.url}><a className={link} href={doc.url} rel="noopener">{doc.kind === "Anlage" ? doc.title : `${doc.kind}${doc.title && doc.title !== doc.kind ? `: ${doc.title}` : ""}`} (PDF)</a></li>)}</ul>;
}

/** Kreistag und Ausschüsse: Termine, öffentliche Beschlüsse, Vorlagen und Kreisrecht aus SessionNet. */
export default function CountyCouncil({ data, now = new Date() }: { data: CountyCouncilData | null; now?: Date }) {
  if (!data) return <section className="rounded-xl border border-slate-800 p-5"><h2 className="text-lg font-semibold">Kreistag Bergstraße</h2><p role="status" className="text-sm text-slate-400">Die Daten aus dem Bürgerinformationssystem des Kreises sind aktuell nicht verfügbar.</p></section>;
  const today = now.toISOString().slice(0, 10);
  const upcoming = data.sessions.filter(s => s.date >= today && s.status !== "held").sort((a, b) => a.date.localeCompare(b.date)).slice(0, 6);
  const held = data.sessions.filter(s => s.status === "held" && s.agenda.length).sort((a, b) => b.date.localeCompare(a.date));
  const regional = [
    ...held.flatMap(s => s.agenda.filter(i => i.municipalities.length).map(i => ({ key: `${s.id}-${i.number}-${i.title}`, title: i.title, municipalities: i.municipalities, context: `${s.body} · ${day(s.date)}`, url: i.proposal?.url ?? s.url, decision: i.decision }))),
    ...data.current_proposals.filter(p => p.municipalities.length).map(p => ({ key: `vo-${p.id}`, title: p.title, municipalities: p.municipalities, context: "Aktuelle Vorlage", url: p.url, decision: null })),
  ];
  const groups = Object.entries(data.council.members.reduce<Record<string, number>>((acc, m) => { const g = m.group ?? "ohne Angabe"; acc[g] = (acc[g] ?? 0) + 1; return acc; }, {})).sort((a, b) => b[1] - a[1]);

  return <section className="rounded-xl border border-slate-800 p-5 space-y-6" aria-labelledby="county-council">
    <div className="space-y-1">
      <h2 id="county-council" className="text-lg font-semibold">Kreistag & Ausschüsse · {data.body}</h2>
      <p className="text-sm text-slate-400">Öffentliche Sitzungen, Beschlüsse und Vorlagen aus dem <a className={link} href={data.portal_url} rel="noopener">Bürgerinformationssystem</a>. Dokumente öffnen beim Kreis. Stand: {new Date(data.generated_at).toLocaleString("de-DE", { timeZone: "Europe/Berlin" })}.</p>
    </div>

    <div className="space-y-2">
      <h3 className="font-medium">Betrifft das Ried</h3>
      {!regional.length ? <p className="text-sm text-slate-400">In den erfassten Tagesordnungen und aktuellen Vorlagen werden Bürstadt, Lampertheim, Biblis und Groß-Rohrheim derzeit nicht ausdrücklich genannt.</p> :
        <ul className="space-y-2">{regional.map(item => <li key={item.key} className="rounded-lg bg-emerald-500/5 border border-emerald-500/20 p-3 text-sm">
          <p className="text-xs text-emerald-300">{item.municipalities.join(", ")} · {item.context}</p>
          <p>{item.url ? <a className={link} href={item.url} rel="noopener">{item.title}</a> : item.title}</p>
          {item.decision && <p className="text-xs text-slate-400">Beschluss: {item.decision}</p>}
        </li>)}</ul>}
    </div>

    <div className="grid gap-6 lg:grid-cols-2">
      <div className="space-y-2">
        <h3 className="font-medium">Nächste Sitzungen</h3>
        {!upcoming.length ? <p className="text-sm text-slate-400">Keine kommenden Sitzungen veröffentlicht.</p> :
          <ul className="space-y-2 text-sm">{upcoming.map(s => <li key={`${s.date}-${s.body}`}>
            <p><span className="font-medium">{day(s.date)}</span>{time(s.start) && ` · ${time(s.start)}`} · {s.url ? <a className={link} href={s.url} rel="noopener">{s.body}</a> : s.body}{!s.public && <span className="text-slate-500"> (nicht öffentlich)</span>}</p>
            <p className="text-xs text-slate-400">{s.place ?? "Ort noch nicht veröffentlicht"}</p>
          </li>)}</ul>}
      </div>
      <div className="space-y-2">
        <h3 className="font-medium">{data.council.name}: {data.council.seats} Sitze</h3>
        <ul className="text-sm space-y-1">{groups.map(([group, count]) => <li key={group} className="flex justify-between gap-4 border-b border-slate-800/60 pb-1"><span>{group}</span><span className="tabular-nums text-slate-300">{count}</span></li>)}</ul>
      </div>
    </div>

    <div className="space-y-3">
      <h3 className="font-medium">Letzte öffentliche Beschlüsse</h3>
      {!held.length ? <p className="text-sm text-slate-400">Noch keine Tagesordnungen erfasst.</p> : held.slice(0, 3).map(s => <details key={`${s.id}-${s.date}`} className="rounded-lg border border-slate-800 p-3" open={s === held[0]}>
        <summary className="cursor-pointer text-sm font-medium">{s.body} · {day(s.date)} <span className="text-slate-400 font-normal">({s.agenda.length} TOP)</span></summary>
        <div className="mt-2 space-y-3">
          <Documents documents={s.documents} />
          <ol className="space-y-2 text-sm">{s.agenda.map(item => <li key={`${item.number}-${item.title}`}>
            <p><span className="text-slate-400 tabular-nums">TOP {item.number}</span> {item.title}{item.proposal && <> · <a className={link} href={item.proposal.url} rel="noopener">Vorlage {item.proposal.number}</a></>}</p>
            {(item.decision || item.vote) && <p className="text-xs text-slate-400">{item.decision && `Beschluss: ${item.decision}`}{item.vote && ` · Abstimmung: ${item.vote}`}</p>}
            <Documents documents={item.documents} />
          </li>)}</ol>
          {s.url && <a className={`${link} text-sm`} href={s.url} rel="noopener">Sitzung im Bürgerinformationssystem</a>}
        </div>
      </details>)}
    </div>

    <div className="grid gap-6 lg:grid-cols-2">
      <div className="space-y-2">
        <h3 className="font-medium">Aktuelle Vorlagen</h3>
        <ul className="space-y-1 text-sm">{data.current_proposals.slice(0, 8).map(p => <li key={p.id}><a className={link} href={p.url} rel="noopener">{p.title}</a></li>)}</ul>
      </div>
      <div className="space-y-2">
        <h3 className="font-medium">Kreisrecht</h3>
        <ul className="space-y-1 text-sm">{data.county_law.map(doc => <li key={doc.url}><a className={link} href={doc.url} rel="noopener">{doc.title}</a></li>)}</ul>
      </div>
    </div>
  </section>;
}
