"use client";

import { useCallback, useEffect, useState } from "react";

export type QuestSession =
  | { status: "loading" }
  | { status: "anonymous" }
  | { status: "unavailable" }
  | {
    status: "loggedIn";
    email: string;
    solved: { number: number; solved_at: string }[];
    preview: boolean;
    /** Personal invitation code for `?von=` links; null until the backend has issued one. */
    referralCode: string | null;
    referredCount: number;
  };

/** Reads the login state from the httpOnly cookie via /api/quest/me. */
export function useQuestSession() {
  const [session, setSession] = useState<QuestSession>({ status: "loading" });
  const [revision, setRevision] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/quest/me", { cache: "no-store", signal: controller.signal })
      .then(async response => {
        if (response.status === 401) return setSession({ status: "anonymous" });
        if (!response.ok) return setSession({ status: "unavailable" });
        const body = await response.json();
        setSession({
          status: "loggedIn",
          email: body.email,
          solved: Array.isArray(body.solved) ? body.solved : [],
          preview: body.preview === true,
          referralCode: typeof body.referral_code === "string" ? body.referral_code : null,
          referredCount: typeof body.referred_count === "number" ? body.referred_count : 0,
        });
      })
      .catch(() => { if (!controller.signal.aborted) setSession({ status: "unavailable" }); });
    return () => controller.abort();
  }, [revision]);

  const refresh = useCallback(() => setRevision(value => value + 1), []);
  const loggedIn = useCallback((email: string, preview = false) => {
    setSession({ status: "loggedIn", email, solved: [], preview, referralCode: null, referredCount: 0 });
    setRevision(value => value + 1);
  }, []);
  const logout = useCallback(async () => {
    try {
      await fetch("/api/quest/logout", { method: "POST" });
    } finally {
      setSession({ status: "anonymous" });
    }
  }, []);

  return { session, refresh, loggedIn, logout };
}
