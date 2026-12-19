import { isMailToken } from "@/lib/questInput";
import { MailX } from "lucide-react";
import type { Metadata } from "next";
import SiteFooter from "../../components/SiteFooter";
import SiteHeader from "../../components/SiteHeader";
import UnsubscribeForm from "./UnsubscribeForm";

export const metadata: Metadata = {
  title: "Quest-Mails abbestellen | HackTheRied",
  description: "E-Mails zur HackTheRied Quest abbestellen.",
  robots: { index: false, follow: false },
};

export default async function QuestUnsubscribePage({ searchParams }: { searchParams: Promise<{ [key: string]: string | string[] | undefined }> }) {
  const raw = (await searchParams).token;
  const token = typeof raw === "string" && isMailToken(raw) ? raw : null;
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <SiteHeader />
      <main className="mx-auto w-full max-w-2xl flex-1 px-4 py-10 sm:px-6 sm:py-14">
        <section className="space-y-5 rounded-3xl border border-slate-800 bg-slate-900/60 p-5 sm:p-8">
          <p className="inline-flex items-center gap-2 text-sm font-medium text-emerald-400"><MailX className="size-4" aria-hidden="true" /> HackTheRied Quest</p>
          <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">Quest-Mails abbestellen</h1>
          <UnsubscribeForm token={token} />
        </section>
      </main>
      <SiteFooter />
    </div>
  );
}
