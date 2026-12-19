// Browser-side storage for the `?von=` invitation code of the HackTheRied Quest.
// Kept in localStorage and a 30-day cookie "htr_ref"; sent as `ref` with the quest login.

const STORAGE_KEY = "htr_ref";
const MAX_AGE = 30 * 24 * 60 * 60;
const CODE = /^[a-z0-9]{1,12}$/;

function normalize(value: string | null | undefined): string | null {
  const code = value?.trim().toLowerCase() ?? "";
  return CODE.test(code) ? code : null;
}

function readCookie(): string | null {
  const match = document.cookie.split(";").map(part => part.trim()).find(part => part.startsWith(`${STORAGE_KEY}=`));
  return match ? match.slice(STORAGE_KEY.length + 1) : null;
}

/** Stores the code from `?von=` of the given search string, if it is valid. */
export function rememberReferralFromSearch(search: string) {
  const code = normalize(new URLSearchParams(search).get("von"));
  if (!code) return;
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ code, expires: Date.now() + MAX_AGE * 1000 }));
  } catch {
    // Private mode or blocked storage: the cookie still carries the code.
  }
  const secure = window.location.protocol === "https:" ? "; Secure" : "";
  document.cookie = `${STORAGE_KEY}=${code}; Max-Age=${MAX_AGE}; Path=/; SameSite=Lax${secure}`;
}

export function readReferral(): string | null {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? "null");
    if (stored && typeof stored.code === "string" && typeof stored.expires === "number" && stored.expires > Date.now()) {
      const code = normalize(stored.code);
      if (code) return code;
    }
  } catch {
    // Fall back to the cookie below.
  }
  return normalize(readCookie());
}

/** After a successful login the code has done its job. */
export function forgetReferral() {
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch {
    // ignore
  }
  document.cookie = `${STORAGE_KEY}=; Max-Age=0; Path=/; SameSite=Lax`;
}
