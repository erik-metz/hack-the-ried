import type { Metadata } from "next";
import AufbauClient from "./AufbauClient";
import "./aufbau.css";

export const metadata: Metadata = {
  title: "Aufbauanleitung Sensorbox · HackTheRied",
  description: "Bebilderte Aufbauanleitung für die HackTheRied-Sensorbox, Schritt für Schritt.",
  robots: { index: false, follow: false },
};

export default function AufbauPage() {
  return <AufbauClient />;
}
