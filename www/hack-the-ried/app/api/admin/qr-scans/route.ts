import { isAuthenticated } from "@/lib/adminAuth";
import { getScanList } from "@/lib/adminOverview";
import { SCAN_KINDS, type ScanKind } from "@/lib/qrScans";
import { NextRequest, NextResponse } from "next/server";

const headers = { "Cache-Control": "private, no-store" };

export async function GET(request: NextRequest) {
  if (!(await isAuthenticated())) return NextResponse.json({ error: "Nicht autorisiert." }, { status: 401, headers });
  const params = request.nextUrl.searchParams;
  const before = params.get("before") ?? "";
  const qrId = params.get("qr_id") ?? "";
  const days = params.get("days") ?? "0";
  const kind = params.get("kind") ?? "";
  if ((before && (!/^[1-9]\d{0,18}$/.test(before) || BigInt(before) > BigInt("9223372036854775807")))
    || (qrId && !/^(?:[1-9]|10)$/.test(qrId)) || !["0", "30", "90", "365"].includes(days)
    || (kind && !SCAN_KINDS.includes(kind as ScanKind))) {
    return NextResponse.json({ error: "Ungültiger Filter." }, { status: 400, headers });
  }
  try {
    return NextResponse.json(await getScanList(before, qrId, Number(days), kind as ScanKind | ""), { headers });
  } catch {
    return NextResponse.json({ error: "QR-Code-Scans konnten nicht geladen werden." }, { status: 503, headers });
  }
}
