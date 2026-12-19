// Server-side input validation for the quest and hackathon forms. Pure functions without
// imports so they can be tested directly with node --test.

export type Validation<T> = { ok: true; data: T } | { ok: false; error: string };

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function normalizeEmail(value: unknown): string | null {
  if (typeof value !== "string") return null;
  const email = value.trim().toLowerCase();
  return email.length <= 254 && EMAIL_PATTERN.test(email) ? email : null;
}

/** Session tokens come from secrets.token_urlsafe(32): 43 URL-safe characters. */
export function isSessionToken(value: unknown): value is string {
  return typeof value === "string" && /^[A-Za-z0-9_-]{20,128}$/.test(value);
}

/** Invitation codes from `?von=` links: a-z0-9, at most 12 characters (the backend issues 6–8). */
export function normalizeReferralCode(value: unknown): string | null {
  if (typeof value !== "string") return null;
  const code = value.trim().toLowerCase();
  return /^[a-z0-9]{1,12}$/.test(code) ? code : null;
}

/** Tokens in quest mail unsubscribe links (secrets.token_urlsafe(32)). */
export function isMailToken(value: unknown): value is string {
  return typeof value === "string" && /^[A-Za-z0-9_-]{20,128}$/.test(value);
}

export interface QuestLogin {
  email: string;
  age_confirmed: true;
  ref?: string;
}

/** An invalid invitation code never blocks the login; it is simply dropped. */
export function validateQuestLogin(body: unknown): Validation<QuestLogin> {
  const value = (body && typeof body === "object" ? body : {}) as Record<string, unknown>;
  const email = normalizeEmail(value.email);
  if (!email) return { ok: false, error: "Bitte gib eine gültige E-Mail-Adresse ein." };
  if (value.age_confirmed !== true) {
    return { ok: false, error: "Bitte bestätige, dass du mindestens 16 Jahre alt bist oder deine Eltern einverstanden sind." };
  }
  const ref = normalizeReferralCode(value.ref);
  return { ok: true, data: ref ? { email, age_confirmed: true, ref } : { email, age_confirmed: true } };
}

export const MAX_ANSWER_LENGTH = 200;

export function validateQuestAnswer(body: unknown): Validation<{ answer: string }> {
  const value = (body && typeof body === "object" ? body : {}) as Record<string, unknown>;
  if (typeof value.answer !== "string") return { ok: false, error: "Bitte gib eine Antwort ein." };
  const answer = value.answer.trim();
  if (!answer) return { ok: false, error: "Bitte gib eine Antwort ein." };
  if (answer.length > MAX_ANSWER_LENGTH) return { ok: false, error: `Die Antwort darf höchstens ${MAX_ANSWER_LENGTH} Zeichen lang sein.` };
  return { ok: true, data: { answer } };
}

export type HackathonDays = "18" | "19" | "both";
export const HACKATHON_DAY_LABELS: Record<HackathonDays, string> = {
  "18": "Donnerstag, 18. Februar",
  "19": "Freitag, 19. Februar",
  both: "Beide Tage",
};

export type HackathonTeamStatus = "has_team" | "looking" | "solo";
export const HACKATHON_TEAM_LABELS: Record<HackathonTeamStatus, string> = {
  has_team: "Hat schon ein Team",
  looking: "Sucht ein Team",
  solo: "Macht allein mit",
};
export const MAX_TEAM_NAME_LENGTH = 100;

export interface HackathonRegistration {
  email: string;
  name: string;
  age: number;
  school: string | null;
  diet: string | null;
  days: HackathonDays;
  parent_consent: boolean;
  consent: true;
  team_status: HackathonTeamStatus | null;
  /** Only kept for team_status "has_team". */
  team_name: string | null;
}

function optionalText(value: unknown, max: number): string | null | undefined {
  if (value == null) return null;
  if (typeof value !== "string") return undefined;
  const text = value.trim();
  if (text.length > max) return undefined;
  return text || null;
}

export function validateHackathonRegistration(body: unknown): Validation<HackathonRegistration> {
  const value = (body && typeof body === "object" ? body : {}) as Record<string, unknown>;
  const name = typeof value.name === "string" ? value.name.trim() : "";
  if (!name || name.length > 100) return { ok: false, error: "Bitte gib deinen Namen an (höchstens 100 Zeichen)." };
  const email = normalizeEmail(value.email);
  if (!email) return { ok: false, error: "Bitte gib eine gültige E-Mail-Adresse ein." };
  const age = typeof value.age === "string" && /^\d{1,2}$/.test(value.age.trim()) ? Number(value.age) : value.age;
  if (typeof age !== "number" || !Number.isInteger(age) || age < 8 || age > 99) {
    return { ok: false, error: "Bitte gib dein Alter als Zahl zwischen 8 und 99 an." };
  }
  const school = optionalText(value.school, 150);
  if (school === undefined) return { ok: false, error: "Schule oder Organisation darf höchstens 150 Zeichen lang sein." };
  const diet = optionalText(value.diet, 300);
  if (diet === undefined) return { ok: false, error: "Essenswünsche und Allergien dürfen höchstens 300 Zeichen lang sein." };
  if (value.days !== "18" && value.days !== "19" && value.days !== "both") {
    return { ok: false, error: "Bitte wähle aus, an welchen Tagen du dabei bist." };
  }
  const parentConsent = value.parent_consent === true;
  if (age < 18 && !parentConsent) {
    return { ok: false, error: "Bitte bestätige, dass deine Eltern mit der Teilnahme einverstanden sind." };
  }
  const teamStatus = value.team_status == null || value.team_status === "" ? null : value.team_status;
  if (teamStatus !== null && teamStatus !== "has_team" && teamStatus !== "looking" && teamStatus !== "solo") {
    return { ok: false, error: "Bitte wähle bei „Team“ eine der Möglichkeiten aus." };
  }
  const teamName = optionalText(value.team_name, MAX_TEAM_NAME_LENGTH);
  if (teamName === undefined) return { ok: false, error: `Der Teamname darf höchstens ${MAX_TEAM_NAME_LENGTH} Zeichen lang sein.` };
  if (value.consent !== true) return { ok: false, error: "Bitte stimme der Speicherung deiner Angaben zu." };
  return {
    ok: true,
    data: {
      email, name, age, school, diet, days: value.days, parent_consent: parentConsent, consent: true,
      team_status: teamStatus,
      team_name: teamStatus === "has_team" ? teamName : null,
    },
  };
}

export type QuestMailMode = "off" | "dry-run" | "live";
export const QUEST_MAIL_MODES: readonly QuestMailMode[] = ["off", "dry-run", "live"];

export function isQuestMailMode(value: unknown): value is QuestMailMode {
  return value === "off" || value === "dry-run" || value === "live";
}

/** Campaign and trigger keys such as "w1-share", "welcome", "help-q3" or "comeback-1". */
export function isMailKey(value: unknown): value is string {
  return typeof value === "string" && /^[a-z0-9][a-z0-9_-]{0,63}$/.test(value);
}

/** Segments such as "share", "ontrack", "team_has" or "not_registered". */
export function isMailSegment(value: unknown): value is string {
  return typeof value === "string" && /^[a-z0-9][a-z0-9_-]{0,47}$/.test(value);
}

export function validateTestMail(body: unknown): Validation<{ key: string; segment: string | null; to: string }> {
  const value = (body && typeof body === "object" ? body : {}) as Record<string, unknown>;
  if (!isMailKey(value.key)) return { ok: false, error: "Bitte wähle eine Kampagne aus." };
  const segment = value.segment == null || value.segment === "" ? null : value.segment;
  if (segment !== null && !isMailSegment(segment)) return { ok: false, error: "Ungültiges Segment." };
  const to = normalizeEmail(value.to);
  if (!to) return { ok: false, error: "Bitte gib eine gültige Empfängeradresse ein." };
  return { ok: true, data: { key: value.key, segment, to } };
}

/** CSV cell with protection against spreadsheet formula injection. */
export function csvCell(value: string | number | boolean | null | undefined): string {
  const text = value == null ? "" : String(value);
  const safe = /^[=+\-@\t\r]/.test(text) ? `'${text}` : text;
  return `"${safe.replaceAll('"', '""')}"`;
}

/** Semicolon-separated CSV with BOM and CRLF, matching the existing newsletter export. */
export function csvDocument(header: string[], rows: (string | number | boolean | null | undefined)[][]): string {
  return `﻿${[header.map(csvCell).join(";"), ...rows.map(row => row.map(csvCell).join(";"))].join("\r\n")}`;
}
