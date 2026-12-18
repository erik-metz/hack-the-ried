// Release schedule of the HackTheRied Quest. Pure functions without imports so the
// tests can load this module directly and server, client and banner agree on one clock.

export const QUEST_COUNT = 29;
/** Quest 1 opens on 24 December 2026 at 14:00 Berlin time (CET, UTC+1). */
export const QUEST_FIRST_UNLOCK = "2026-12-24T14:00:00+01:00";
export const QUEST_INTERVAL_DAYS = 2;
const DAY_MS = 24 * 60 * 60 * 1000;
const FIRST_UNLOCK_MS = Date.parse(QUEST_FIRST_UNLOCK);

/**
 * Clock for server components. Pages using it are prerendered and revalidated (ISR),
 * so the value is the render time of the cached page, not of each request.
 */
export function serverRenderTime(): number {
  return Date.now();
}

/** Quest and hackathon links become visible with the first unlock (surprise for 24 December). */
export function isQuestLaunched(now: number): boolean {
  return now >= FIRST_UNLOCK_MS;
}

export function isQuestNumber(value: unknown): value is number {
  return typeof value === "number" && Number.isInteger(value) && value >= 1 && value <= QUEST_COUNT;
}

/** Parses a URL segment such as "7". Leading zeros, signs and other text are rejected. */
export function parseQuestNumber(value: unknown): number | null {
  if (typeof value !== "string" || !/^[1-9]\d?$/.test(value)) return null;
  const number = Number(value);
  return isQuestNumber(number) ? number : null;
}

/** Unlock time of quest n in epoch milliseconds. The whole schedule lies in winter time. */
export function questUnlockMs(number: number): number {
  if (!isQuestNumber(number)) throw new RangeError(`Quest ${number} existiert nicht.`);
  return FIRST_UNLOCK_MS + (number - 1) * QUEST_INTERVAL_DAYS * DAY_MS;
}

export function questUnlockAt(number: number): Date {
  return new Date(questUnlockMs(number));
}

export function isQuestUnlocked(number: number, now: number): boolean {
  return now >= questUnlockMs(number);
}

/** Number of quests that are open at `now` (0 before the start, 29 from the hackathon day on). */
export function openQuestCount(now: number): number {
  if (now < FIRST_UNLOCK_MS) return 0;
  const steps = Math.floor((now - FIRST_UNLOCK_MS) / (QUEST_INTERVAL_DAYS * DAY_MS));
  return Math.min(QUEST_COUNT, steps + 1);
}

/** The next quest that is still locked, or null once all quests are open. */
export function nextQuestUnlock(now: number): { number: number; at: number } | null {
  const number = openQuestCount(now) + 1;
  return number > QUEST_COUNT ? null : { number, at: questUnlockMs(number) };
}

export type QuestBannerState =
  | { phase: "upcoming"; firstUnlock: number }
  | { phase: "running"; openCount: number; total: number };

export function questBannerState(now: number): QuestBannerState {
  const openCount = openQuestCount(now);
  return openCount === 0
    ? { phase: "upcoming", firstUnlock: FIRST_UNLOCK_MS }
    : { phase: "running", openCount, total: QUEST_COUNT };
}

const weekdayFormat = new Intl.DateTimeFormat("de-DE", { weekday: "short", timeZone: "Europe/Berlin" });
const dayMonthFormat = new Intl.DateTimeFormat("de-DE", { day: "2-digit", month: "2-digit", timeZone: "Europe/Berlin" });
const longFormat = new Intl.DateTimeFormat("de-DE", { weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "Europe/Berlin" });

/** "Do., 24.12." */
export function formatUnlockShort(at: number | Date): string {
  const date = typeof at === "number" ? new Date(at) : at;
  const weekday = weekdayFormat.format(date).replace(/\.?$/, ".");
  const parts = dayMonthFormat.formatToParts(date);
  const day = parts.find(part => part.type === "day")?.value ?? "";
  const month = parts.find(part => part.type === "month")?.value ?? "";
  return `${weekday}, ${day}.${month}.`;
}

/** "Donnerstag, 24. Dezember 2026" */
export function formatUnlockLong(at: number | Date): string {
  return longFormat.format(typeof at === "number" ? new Date(at) : at);
}

/** Splits a remaining duration into whole days, hours, minutes and seconds (never negative). */
export function countdownParts(remainingMs: number) {
  const total = Math.max(0, Math.ceil(remainingMs / 1000));
  return {
    days: Math.floor(total / 86400),
    hours: Math.floor((total % 86400) / 3600),
    minutes: Math.floor((total % 3600) / 60),
    seconds: total % 60,
  };
}

/** "2 Tage, 03:04:05", "1 Tag, 00:00:10" or "00:59:59". */
export function formatCountdown(remainingMs: number): string {
  const { days, hours, minutes, seconds } = countdownParts(remainingMs);
  const clock = [hours, minutes, seconds].map(value => String(value).padStart(2, "0")).join(":");
  return days > 0 ? `${days} ${days === 1 ? "Tag" : "Tage"}, ${clock}` : clock;
}

/** "1 Minute 05 Sekunden" style wait time for the answer brake. */
export function formatWait(seconds: number): string {
  const total = Math.max(0, Math.ceil(seconds));
  const minutes = Math.floor(total / 60);
  const rest = total % 60;
  if (minutes === 0) return `${rest} ${rest === 1 ? "Sekunde" : "Sekunden"}`;
  return `${minutes}:${String(rest).padStart(2, "0")} Minuten`;
}
