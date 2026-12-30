import { env } from "@/env";
import { unstable_cache } from "next/cache";
import { botCounts, classifyScans, dailyScans, type ClassifiedScan, type ScanKind } from "@/lib/qrScans";

export interface Subscriber {
  email: string;
  consented_at: string;
  category: string;
  name?: string | null;
  location?: string | null;
  interest?: string | null;
}

export interface QrScan {
  id: string;
  qr_id: string;
  scanned_at: string;
  referrer_host: string | null;
  user_agent: string | null;
  campaign: Record<string, string>;
}

export interface ScanPage {
  items: QrScan[];
  next_cursor: string | null;
  fetched_at: string;
}

export type ClassifiedScanPage = Omit<ScanPage, "items"> & { items: ClassifiedScan[] };

const SCAN_LIST_SIZE = 100;

export const SUBSCRIBERS_CACHE_TAG = "admin-subscribers";

async function backendData<T>(path: string): Promise<T> {
  const response = await fetch(new URL(path, env.BACKEND_API_URL), {
    headers: { Authorization: `Bearer ${env.BACKEND_ADMIN_API_KEY}` },
    cache: "no-store",
    signal: AbortSignal.timeout(5000),
  });
  if (!response.ok) throw new Error("Admin data unavailable");
  return response.json();
}

// Callers must authenticate before reading either cache. Never cache auth decisions.
export const getSubscribers = unstable_cache(async () => ({
  items: await backendData<Subscriber[]>("/api/v1/admin/newsletter/subscribers"),
  fetched_at: new Date().toISOString(),
}), ["admin-subscribers-v1", env.BACKEND_API_URL], {
  revalidate: 60,
  tags: [SUBSCRIBERS_CACHE_TAG],
});

export const getScanPage = unstable_cache(async (before: string, qrId: string, days: number): Promise<ScanPage> => {
  const params = new URLSearchParams({ days: String(days), limit: "100" });
  if (before) params.set("before", before);
  if (qrId) params.set("qr_id", qrId);
  const page = await backendData<Omit<ScanPage, "fetched_at">>(`/api/v1/admin/qr/scans?${params}`);
  return { ...page, fetched_at: new Date().toISOString() };
}, ["admin-qr-scans-v1", env.BACKEND_API_URL], { revalidate: 60 });

// Load every event of the interval: bot bursts are only visible across all QR codes.
export async function getClassifiedScans(days: number) {
  const scans: QrScan[] = [];
  let before = "";
  let fetched_at = "";
  do {
    const page = await getScanPage(before, "", days);
    fetched_at ||= page.fetched_at;
    scans.push(...page.items);
    before = page.next_cursor ?? "";
  } while (before);
  return { items: classifyScans(scans), fetched_at };
}

export async function getScanActivity(days: number) {
  const { items, fetched_at } = await getClassifiedScans(days);
  return { items: dailyScans(items), bots: botCounts(items), fetched_at };
}

export async function getScanList(before: string, qrId: string, days: number, kind: ScanKind | ""): Promise<ClassifiedScanPage> {
  const { items, fetched_at } = await getClassifiedScans(days);
  const matching = items.filter(scan => (!qrId || scan.qr_id === qrId) && (!kind || scan.kind === kind)
    && (!before || BigInt(scan.id) < BigInt(before)));
  const page = matching.slice(0, SCAN_LIST_SIZE);
  return { items: page, next_cursor: matching.length > page.length ? page[page.length - 1].id : null, fetched_at };
}
