"use client";
import { usePublicDatasets } from "@/lib/hooks/usePublicDatasets";
import CountyCouncil, { type CountyCouncilData } from "./CountyCouncil";
const PATHS = ["collected/civic/county-council/kreis-bergstrasse"];
export default function CountyCouncilSection() {
  const publication = usePublicDatasets<[CountyCouncilData]>(PATHS);
  if (!publication) return <p role="status">Kreistagsdaten werden geladen…</p>;
  const [council] = publication.results;
  return <CountyCouncil data={council.status === "fulfilled" ? council.value : null} />;
}
