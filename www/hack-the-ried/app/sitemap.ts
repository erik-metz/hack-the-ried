import type { MetadataRoute } from "next";
import { siteOrigin } from "@/lib/siteOrigin";
import { isQuestLaunched } from "@/lib/questSchedule";

// Quest and hackathon pages are a surprise for 24 December and only listed from then on.
export const revalidate = 3600;
const launchPaths = new Set(["/hackathon", "/quest", "/quest/anleitung"]);

const publicPaths = [
  "/",
  "/bauen-wohnen",
  "/branding",
  "/daten",
  "/datenschutz",
  "/demografie",
  "/energie/markt",
  "/g/1",
  "/hackathon",
  "/haushalt",
  "/impressum",
  "/karte",
  "/quellen",
  "/quest",
  "/quest/anleitung",
  "/regionalatlas",
  "/regionalatlas/bahn",
  "/sensor-bauen",
  "/statistik",
  "/termine",
  "/umwelt",
  "/umwelt/abfluss",
  "/umwelt/biodiversitaet",
  "/umwelt/boden",
  "/umwelt/pollen",
  "/umwelt/referenzdaten",
  "/wahlen",
  "/wirtschaft",
];

export default function sitemap(): MetadataRoute.Sitemap {
  const launched = isQuestLaunched(Date.now());
  return publicPaths.filter((path) => launched || !launchPaths.has(path)).map((path) => ({ url: new URL(path, siteOrigin).href }));
}
