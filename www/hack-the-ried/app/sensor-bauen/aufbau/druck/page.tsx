import type { Metadata } from "next";
import { SEITEN } from "@/lib/aufbauData";
import AufbauSeite from "../AufbauSeite";
import "../aufbau.css";

export const metadata: Metadata = { title: "Aufbauanleitung Sensorbox (Druck) · HackTheRied", robots: { index: false, follow: false } };

// Alle Seiten untereinander, A4 quer. Daraus erzeugt hardware/sensor-node/v2/aufbau/pdf.mjs das PDF.
export default function AufbauDruckPage() {
  return <main className="aufbau-druck bg-white">{SEITEN.map((s, i) => <AufbauSeite key={s.titel} index={i} eager />)}</main>;
}
