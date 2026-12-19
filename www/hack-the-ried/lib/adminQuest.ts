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
  team_status?: "has_team" | "looking" | "solo" | null;
  team_name?: string | null;
  created_at: string;
  updated_at: string | null;
}

export type QuestMailMode = "off" | "dry-run" | "live";
export type QuestMailCampaignStatus = "upcoming" | "due" | "done" | "expired";

export interface QuestMailCampaign {
  key: string;
  title: string;
  send_at: string;
  status: QuestMailCampaignStatus;
  segments: { segment: string; count: number }[];
  sent: number;
  failed: number;
  skipped: number;
}

export interface QuestMailOverview {
  mode: QuestMailMode;
  api_key_configured: boolean;
  webhook_configured: boolean;
  campaigns: QuestMailCampaign[];
  triggered: { key: string; sent_total: number }[];
  recent: { email: string; mail_key: string; segment: string | null; status: string; created_at: string }[];
}

export interface QuestMailPreview {
  subject: string;
  html: string;
  text: string;
}

export interface QuestReferralItem {
  email: string;
  referral_code: string | null;
  referred_count: number;
}

/** Carries the backend status so routes can tell validation errors from outages. */
export class AdminBackendError extends Error {
  constructor(path: string, readonly status: number, readonly detail: string | null = null) {
    super(`Admin backend ${path} answered ${status}`);
  }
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
  if (!response.ok) {
    let detail: string | null = null;
    try {
      const body = await response.json();
      if (typeof body?.detail === "string") detail = body.detail.slice(0, 300);
    } catch {
      // No JSON body.
    }
    throw new AdminBackendError(path, response.status, detail);
  }
  return response.status === 204 ? (undefined as T) : response.json();
}
