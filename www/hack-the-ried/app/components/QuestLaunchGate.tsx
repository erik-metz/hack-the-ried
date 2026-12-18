"use client";

import { useSyncExternalStore, type ReactNode } from "react";
import { isQuestLaunched } from "@/lib/questSchedule";

// The quest and the hackathon registration are a surprise for 24 December, 14:00.
// Links stay hidden until then; the check repeats every 30 s so they appear without a reload.
function subscribe(onChange: () => void) {
  const timer = window.setInterval(onChange, 30_000);
  return () => window.clearInterval(timer);
}

const launchedNow = () => isQuestLaunched(Date.now());
// Server render and hydration never show the links; the client switches after mount.
const launchedOnServer = () => false;

export function useQuestLaunched(): boolean {
  return useSyncExternalStore(subscribe, launchedNow, launchedOnServer);
}

export default function QuestLaunchGate({ children }: { children: ReactNode }) {
  return useQuestLaunched() ? <>{children}</> : null;
}
