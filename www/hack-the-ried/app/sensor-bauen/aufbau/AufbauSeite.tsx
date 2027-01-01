import Image from "next/image";
import { ADERFARBE, FARBEN_VORLAEUFIG, KAPITEL, SCHRITTNUMMER, SCHRITTE, SEITEN, type Hinweis, type Karte, type Seite } from "@/lib/aufbauData";
import Icon from "./Icon";

const quelle = (bild: string) => (bild.startsWith("/") ? bild : `/sensor-bauen/aufbau/${bild}.webp`);

function Bild({ bild, alt, eager }: { bild: string; alt: string; eager?: boolean }) {
  return <Image src={quelle(bild)} alt={alt} fill unoptimized loading={eager ? "eager" : undefined} className="object-contain" sizes="100vw" />;
}

function KartenRaster({ seite, eager }: { seite: Seite; eager?: boolean }) {
  const karten = seite.karten ?? [], spalten = seite.spalten ?? 4, zeilen = Math.ceil(karten.length / spalten), dicht = zeilen > 2;
  return <ul className="grid h-full w-full gap-[1.2cqw]" style={{ gridTemplateColumns: `repeat(${spalten}, minmax(0, 1fr))`, gridTemplateRows: `repeat(${zeilen}, minmax(0, ${zeilen === 1 ? "36cqw" : "1fr"}))`, alignContent: "center" }}>
    {karten.map((k) => <li key={k.titel} className="relative flex min-h-0 flex-col rounded-[1cqw] border-[0.2cqw] bg-white p-[0.8cqw] text-center"
      style={{ borderColor: k.art === "gut" ? "#16a34a" : k.art === "schlecht" ? "#dc2626" : "#cbd5e1" }}>
      <div className="relative min-h-0 flex-1">{k.bild ? <Bild bild={k.bild} alt="" eager={eager} /> : k.icon && <Icon name={k.icon} className="absolute inset-0 m-auto h-[88%] max-h-[14cqw] w-auto max-w-full" />}</div>
      <p className={`font-bold leading-tight ${dicht ? "text-[1.55cqw]" : "text-[1.9cqw]"}`}>{k.anzahl !== undefined && <span className="mr-[0.5cqw] text-[1.25em] font-black">{k.anzahl}×</span>}{k.titel}</p>
      {k.unter && <p className={`leading-tight text-slate-600 ${dicht ? "text-[1.3cqw]" : "text-[1.55cqw]"}`}>{k.unter}</p>}
      {k.art && <span aria-label={k.art === "gut" ? "richtig" : "falsch"} className="absolute right-[0.6cqw] top-[0.6cqw] grid h-[3.6cqw] w-[3.6cqw] place-items-center rounded-full text-[2.4cqw] font-black leading-none text-white" style={{ background: k.art === "gut" ? "#16a34a" : "#dc2626" }}>{k.art === "gut" ? "✓" : "✕"}</span>}
      {seite.haken && <span aria-hidden className="absolute right-[0.7cqw] top-[0.7cqw] h-[2.2cqw] w-[2.2cqw] rounded-[0.4cqw] border-[0.25cqw] border-slate-800 bg-white" />}
    </li>)}
  </ul>;
}

function Teilekasten({ teile, eager }: { teile: Karte[]; eager?: boolean }) {
  return <ul aria-label="Teile für diesen Schritt" className="flex gap-[1cqw] self-start rounded-[1cqw] border-[0.25cqw] border-slate-800 bg-white p-[1cqw]">
    {teile.map((k) => <li key={k.titel} className="w-[10cqw] text-center">
      <div className="relative h-[7cqw]">{k.bild && <Bild bild={k.bild} alt="" eager={eager} />}</div>
      <p className="text-[2.4cqw] font-black leading-none">{k.anzahl}×</p>
      <p className="mt-[0.3cqw] text-[1.3cqw] leading-tight">{k.titel}{k.unter ? ` · ${k.unter}` : ""}</p>
    </li>)}
  </ul>;
}

function Hinweise({ hinweise }: { hinweise: Hinweis[] }) {
  return <ul className="flex flex-wrap gap-[1.2cqw]">{hinweise.map((h) => <li key={h.text} className="flex flex-1 items-center gap-[1cqw] rounded-[1cqw] border-[0.2cqw] px-[1.2cqw] py-[0.7cqw] text-[1.75cqw] font-semibold leading-snug"
    style={h.art === "achtung" ? { background: "#fff1e6", borderColor: "#ff7a00" } : h.art === "offen" ? { background: "#fef9c3", borderColor: "#a16207", borderStyle: "dashed" } : { background: "#f8fafc", borderColor: "#cbd5e1" }}>
    <Icon name={h.icon} className="h-[4cqw] w-[4cqw] shrink-0" /><span>{h.art === "offen" && "Noch offen: "}{h.text}</span>
  </li>)}</ul>;
}

function Pinplan({ pins }: { pins: NonNullable<Seite["pins"]> }) {
  const h = 13, y = (i: number) => 14 + i * h, H = y(pins.reihen.length) + 1;
  return <svg viewBox={`0 0 120 ${H}`} className="h-full max-h-full w-full" role="img" aria-label={pins.reihen.map(([a, , b]) => `${a} an ${b}`).join(", ")} fontFamily="Arial, sans-serif">
    <g fontSize="4.6" fontWeight="800" fill="#12171c"><text x="1" y="7">{pins.links}</text><text x="119" y="7" textAnchor="end">{pins.rechts}</text></g>
    {pins.reihen.map(([pin, ader, ziel], i) => <g key={pin} transform={`translate(0 ${y(i)})`}>
      {ader === "frei" ? <path d="M34 4.5h20" stroke="#94a3b8" strokeWidth="1" strokeDasharray="2 2" /> : <><path d="M34 4.5h34" stroke="#12171c" strokeWidth="4.4" /><path d="M34 4.5h34" stroke={ADERFARBE[ader]} strokeWidth="3" /></>}
      <rect x=".6" y="0" width="34" height="9" rx="1.6" fill="#22303c" /><text x="17.6" y="6.1" fill="#fff" fontSize={pin.length > 9 ? 3.8 : 4.6} fontWeight="700" textAnchor="middle">{pin}</text>
      <rect x="68" y="0" width="51.4" height="9" rx="1.6" fill={ader === "frei" ? "#f1f5f9" : "#fff"} stroke={ader === "frei" ? "#cbd5e1" : "#12171c"} strokeWidth=".7" /><text x="93.7" y="6" fill={ader === "frei" ? "#64748b" : "#12171c"} fontSize="4.2" fontWeight="700" textAnchor="middle">{ziel}</text>
    </g>)}
  </svg>;
}

/** Eine Seite im Format A4 quer. Alle Maße hängen an der Breite (cqw), Bildschirm und PDF sind dadurch gleich. */
export default function AufbauSeite({ index, eager }: { index: number; eager?: boolean }) {
  const s = SEITEN[index], k = KAPITEL[s.kapitel], nr = SCHRITTNUMMER[index];
  if (index === 0) return <div className="aufbau-blatt"><div className="flex h-full">
    <div className="flex w-[52%] flex-col justify-between p-[5cqw]">
      <p className="text-[2.2cqw] font-bold text-emerald-700">HackTheRied</p>
      <div><h2 className="text-[8cqw] font-black leading-none">Sensorbox</h2><p className="mt-[1.5cqw] text-[3.2cqw] font-semibold text-slate-600">Aufbauanleitung</p>
        <p className="mt-[3cqw] text-[2cqw] text-slate-600">{SCHRITTE} Schritte · 8 Sensoren · 1 Box für das Ried</p></div>
      <p className="text-[1.5cqw] text-slate-500">Version 1, Entwurf{FARBEN_VORLAEUFIG ? " · Farben der Druckteile vorläufig" : ""}</p>
    </div>
    <div className="relative flex-1"><Bild bild={s.bild!} alt={s.bildText ?? ""} eager={eager} /></div>
  </div></div>;
  return <div className="aufbau-blatt"><div className="flex h-full flex-col gap-[1.3cqw] p-[2.4cqw] pb-[1.4cqw]">
    <header className="flex items-center gap-[1.8cqw]">
      {nr && <span className="text-[7cqw] font-black leading-[0.8] tabular-nums" style={{ color: k.farbe }}>{nr}</span>}
      <h2 className="flex-1 text-[3.3cqw] font-extrabold leading-tight">{s.titel}</h2>
      <span className="rounded-full px-[1.6cqw] py-[0.5cqw] text-[1.5cqw] font-bold text-white" style={{ background: k.farbe }}>{k.name}</span>
    </header>
    <div className="flex min-h-0 flex-1 gap-[1.6cqw]">
      {s.karten ? <KartenRaster seite={s} eager={eager} /> : <>
        {s.teile && <Teilekasten teile={s.teile} eager={eager} />}
        {s.bild && <div className="relative min-w-0 flex-1"><Bild bild={s.bild} alt={s.bildText ?? ""} eager={eager} /></div>}
        {s.pins && <div className="w-[46%] self-center"><Pinplan pins={s.pins} /></div>}
      </>}
    </div>
    {s.befehl && <p className="rounded-[1cqw] bg-slate-900 px-[1.6cqw] py-[1.1cqw] font-mono text-[1.75cqw] font-semibold text-emerald-300">{s.befehl}</p>}
    {s.hinweise && <Hinweise hinweise={s.hinweise} />}
    <footer className="flex items-center justify-between text-[1.2cqw] text-slate-500"><span>HackTheRied Sensorbox · Entwurf</span><span>{index + 1} / {SEITEN.length}</span></footer>
  </div></div>;
}
