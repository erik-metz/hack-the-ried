"use client";

import { rememberReferralFromSearch } from "@/lib/questReferral";
import { useEffect } from "react";

/** Remembers a `?von=` invitation code on any page so the later quest login can send it as `ref`. */
export default function ReferralCapture() {
  useEffect(() => {
    if (window.location.search.includes("von=")) rememberReferralFromSearch(window.location.search);
  }, []);
  return null;
}
