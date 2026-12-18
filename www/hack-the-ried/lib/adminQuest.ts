import { env } from "@/env";

// Admin data for the quest and the hackathon. Callers must check isAuthenticated() first;
// the admin key never leaves the server.

export interface QuestOverviewItem {
  number: number;
  title: string;
  unlock_at: string;
  solves: number;
  attempts: number;
  first_solved_at: string | null;
}

export interface QuestOverview {
  participants: number;
  quests: QuestOverviewItem[];
  recent_solves: { email: string; number: number; solved_at: string; attempts: number }[];
}

export interface QuestParticipant {
  email: string;
  created_at: string;
  last_seen_at: string | null;
  solved_count: number;
  last_solved_at: string | null;
  solves: { number: number; solved_at: string; attempts: number }[];
}

export interface WrongAnswer {
  answer_normalized: string;
  count: number;
}

export interface HackathonRegistrationItem {
  email: string;
  name: string;
  age: number;
  school: string | null;
  diet: string | null;
  days: "18" | "19" | "both";
  parent_consent: boolean;
  created_at: string;
  updated_at: string | null;
}

export async function adminBackend<T>(path: string, init: { method?: string; body?: unknown } = {}): Promise<T> {
  const response = await fetch(new URL(`/api/v1${path}`, env.BACKEND_API_URL), {
    method: init.method ?? "GET",
    headers: {
      Authorization: `Bearer ${env.BACKEND_ADMIN_API_KEY}`,
      ...(init.body === undefined ? {} : { "Content-Type": "application/json" }),
    },
    body: init.body === undefined ? undefined : JSON.stringify(init.body),
    cache: "no-store",
    signal: AbortSignal.timeout(8000),
  });
  if (!response.ok) throw new Error(`Admin backend ${path} answered ${response.status}`);
  return response.status === 204 ? (undefined as T) : response.json();
}
