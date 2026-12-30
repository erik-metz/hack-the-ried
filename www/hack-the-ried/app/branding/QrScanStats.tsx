import { getScanActivity } from "@/lib/adminOverview";
import { sumScans, type DailyScan } from "@/lib/qrScans";
import { connection } from "next/server";

const qrCodes = [
  { id: "1", label: "Aufkleber", color: "#34D399" },
  { id: "2", label: "Flyer", color: "#2DD4BF" },
  { id: "3", label: "Präsentationen", color: "#A3E635" },
  { id: "4", label: "Pressetermin November 2026", color: "#38BDF8" },
  { id: "5", label: "Reserve 5", color: "#C084FC" },
  { id: "6", label: "Reserve 6", color: "#FBBF24" },
  { id: "7", label: "Reserve 7", color: "#FB7185" },
  { id: "8", label: "Reserve 8", color: "#FB923C" },
  { id: "9", label: "Reserve 9", color: "#818CF8" },
  { id: "10", label: "Reserve 10", color: "#F472B6" },
];

async function loadDailyScans(): Promise<DailyScan[] | null> {
  try {
    return (await getScanActivity(30)).items;
  } catch {
    return null;
  }
}

export default async function QrScanStats() {
  // Render per request; the cached backend pages alone would let the build freeze these numbers.
  await connection();
  const dailyScans = await loadDailyScans();
  const dates = Array.from({ length: 30 }, (_, index) => {
    const date = new Date();
    date.setUTCHours(0, 0, 0, 0);
    date.setUTCDate(date.getUTCDate() - (29 - index));
    return date.toISOString().slice(0, 10);
  });
  const overall = sumScans(dailyScans ?? []);
  const maxScans = Math.max(1, ...(dailyScans ?? []).map((row) => row.person));

  return (
    <section aria-labelledby="scan-statistics-title" className="scroll-mt-24 pt-16 sm:pt-20">
      <div className="mb-7 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.16em] text-emerald-400">QR-Statistik</p>
          <h2 id="scan-statistics-title" className="mt-2 text-3xl font-semibold tracking-tight sm:text-4xl">Scans der letzten 30 Tage</h2>
        </div>
        <p className="max-w-xl text-sm leading-relaxed text-slate-400">Tägliche Scans je QR-Code, die nach Personen mit Handy aussehen.{dailyScans && ` Nicht eingerechnet: ${overall.bot} Aufrufe durch Bots und ${overall.unclear} unklare Aufrufe, etwa am Computer.`} Die Zuordnung ist eine Schätzung.</p>
      </div>

      {dailyScans === null ? (
        <p className="rounded-xl border border-slate-800 bg-slate-900/50 p-5 text-sm text-slate-400">Die QR-Statistik ist gerade nicht verfügbar.</p>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {qrCodes.map((qr) => {
            const qrRows = new Map(dailyScans.filter((row) => row.qr_id === qr.id).map((row) => [row.day, row.person]));
            const total = sumScans(dailyScans, qr.id).person;
            return (
              <article key={qr.id} className="rounded-2xl border border-slate-800 bg-slate-900/65 p-5">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-[0.14em] text-slate-400">QR · {qr.id.padStart(2, "0")}</p>
                    <h3 className="mt-1 text-lg font-semibold text-white">{qr.label}</h3>
                  </div>
                  <p className="text-right"><strong className="block text-2xl font-semibold text-white">{total}</strong><span className="text-xs text-slate-500">Scans</span></p>
                </div>
                <div className="mt-5 grid h-20 items-end gap-[2px]" style={{ gridTemplateColumns: `repeat(${dates.length}, minmax(0, 1fr))` }} role="img" aria-label={`Tägliche Scans für QR-Code ${qr.id} in den letzten 30 Tagen`}>
                  {dates.map((date) => {
                    const scans = qrRows.get(date) ?? 0;
                    const height = scans ? Math.max(8, (scans / maxScans) * 100) : 3;
                    return <span key={date} title={`${date}: ${scans} Scans`} className="min-w-0 rounded-t-sm" style={{ height: `${height}%`, backgroundColor: scans ? qr.color : "#1E293B", opacity: scans ? 0.9 : 0.7 }} />;
                  })}
                </div>
                <div className="mt-2 flex justify-between text-[11px] text-slate-500"><span>vor 30 Tagen</span><span>heute</span></div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
