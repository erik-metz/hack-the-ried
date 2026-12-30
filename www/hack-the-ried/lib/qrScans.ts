import type { QrScan } from "./adminOverview";

/**
 * person:  Handy-Browser ohne Referrer – so sieht ein echter Kamera-Scan aus.
 * unclear: Desktop-Browser oder Klick auf einen Link. Mensch oder getarnter Bot, aber kein sicherer Scan.
 * bot:     gibt sich als Bot zu erkennen oder ruft mehrere Codes kurz nacheinander ab.
 */
export type ScanKind = "person" | "unclear" | "bot";
export const SCAN_KINDS: readonly ScanKind[] = ["person", "unclear", "bot"];
export const SCAN_KIND_LABELS: Record<ScanKind, string> = { person: "Personen", unclear: "Unklar", bot: "Bots" };

export type ClassifiedScan = QrScan & { kind: ScanKind; bot_name: string | null };
export type DailyScan = { day: string; qr_id: string } & Record<ScanKind, number>;
export interface BotCount { name: string; qr_id: string; scans: number }

const DISGUISED_BOT = "Als Browser getarnt";
const BURST_WINDOW_MS = 5 * 60_000;
const BURST_CODES = 3;
// "CUBOT" ist eine Handymarke, kein Bot.
const BOT_PATTERN = /(?<!cu)bot\b|crawl|spider|slurp|scrap|externalagent|externalhit|headless|lighthouse|preview|compatible;|\+https?:/i;

/** Name des Bots oder null, wenn die Kennung wie ein normaler Browser aussieht. */
export function declaredBot(userAgent: string | null): string | null {
  const agent = userAgent?.trim();
  if (!agent) return "Ohne Browserkennung";
  // Alle gängigen Browser melden sich mit "Mozilla/"; Skripte und Vorschau-Dienste oft nicht.
  if (agent.startsWith("Mozilla/") && !BOT_PATTERN.test(agent)) return null;
  const name = agent.match(/compatible; ([^/;)]+)/i)?.[1]
    ?? agent.match(/([\w-]*(?:bot|crawler|spider|externalhit|headless\w*|lighthouse))\b/i)?.[1]
    ?? agent.split(/[/\s(]/)[0];
  return name.trim().slice(0, 60) || "Unbekannter Bot";
}

function looksLikeCameraScan(scan: QrScan): boolean {
  return !scan.referrer_host && /Mobi|Android|iPhone|iPad/i.test(scan.user_agent ?? "");
}

/** Braucht alle Codes des Zeitraums: Ein vorab gefilterter Code würde Serienabrufe verbergen. */
export function classifyScans(scans: QrScan[]): ClassifiedScan[] {
  const result = scans.map((scan): ClassifiedScan => {
    const bot_name = declaredBot(scan.user_agent);
    return { ...scan, bot_name, kind: bot_name ? "bot" : looksLikeCameraScan(scan) ? "person" : "unclear" };
  });
  const unclear = result.filter(scan => scan.kind === "unclear")
    .map(scan => ({ scan, time: Date.parse(scan.scanned_at) }))
    .sort((a, b) => a.time - b.time);
  let start = 0;
  for (let end = 0; end < unclear.length; end++) {
    while (unclear[end].time - unclear[start].time > BURST_WINDOW_MS) start++;
    const window = unclear.slice(start, end + 1);
    if (new Set(window.map(({ scan }) => scan.qr_id)).size < BURST_CODES) continue;
    for (const { scan } of window) {
      scan.kind = "bot";
      scan.bot_name = DISGUISED_BOT;
    }
  }
  return result;
}

export function dailyScans(scans: ClassifiedScan[]): DailyScan[] {
  const rows = new Map<string, DailyScan>();
  for (const scan of scans) {
    const day = new Date(scan.scanned_at).toISOString().slice(0, 10);
    const key = `${day}|${scan.qr_id}`;
    const row = rows.get(key) ?? { day, qr_id: scan.qr_id, person: 0, unclear: 0, bot: 0 };
    row[scan.kind]++;
    rows.set(key, row);
  }
  return [...rows.values()].sort((a, b) => a.day.localeCompare(b.day) || Number(a.qr_id) - Number(b.qr_id));
}

export function botCounts(scans: ClassifiedScan[]): BotCount[] {
  const rows = new Map<string, BotCount>();
  for (const { kind, bot_name, qr_id } of scans) {
    if (kind !== "bot" || !bot_name) continue;
    const key = `${bot_name}|${qr_id}`;
    const row = rows.get(key) ?? { name: bot_name, qr_id, scans: 0 };
    row.scans++;
    rows.set(key, row);
  }
  return [...rows.values()];
}

export function sumScans(items: DailyScan[], qrId = ""): Record<ScanKind, number> {
  const total = { person: 0, unclear: 0, bot: 0 };
  for (const item of items) {
    if (qrId && item.qr_id !== qrId) continue;
    for (const kind of SCAN_KINDS) total[kind] += item[kind];
  }
  return total;
}
