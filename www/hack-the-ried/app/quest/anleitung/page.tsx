import { ArrowRight, Bot, CalendarDays, Gift, Globe, Mail, ShieldCheck, Users } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import SiteFooter from "../../components/SiteFooter";
import SiteHeader from "../../components/SiteHeader";

export const metadata: Metadata = {
  title: "Anleitung | HackTheRied Quest",
  description: "So funktioniert die HackTheRied Quest: alle zwei Tage um 14 Uhr eine neue Quest bis zum Hackathon, nur mit dem Browser lösbar, KI-Hilfe ausdrücklich erlaubt.",
};

const MCP_URL = "https://hack-the-ried.duckdns.org/mcp";

function Section({ icon: Icon, title, children }: { icon: React.ComponentType<{ className?: string }>; title: string; children: React.ReactNode }) {
  return (
    <section className="space-y-3 rounded-3xl border border-slate-800 bg-slate-900/40 p-5 sm:p-7">
      <h2 className="flex items-center gap-2.5 text-xl font-semibold"><Icon className="size-5 shrink-0 text-emerald-400" aria-hidden="true" />{title}</h2>
      <div className="space-y-3 leading-relaxed text-slate-300">{children}</div>
    </section>
  );
}

const linkClass = "text-emerald-300 underline underline-offset-2 hover:text-emerald-200";

export default function QuestGuidePage() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <SiteHeader />
      <main className="mx-auto w-full max-w-3xl flex-1 space-y-6 px-4 py-8 sm:px-6 sm:py-12">
        <header className="space-y-3">
          <Link href="/quest" className="text-sm text-slate-400 hover:text-emerald-300"><span aria-hidden="true">←</span> Zur Quest-Übersicht</Link>
          <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">So funktioniert die HackTheRied Quest</h1>
          <p className="text-lg leading-relaxed text-slate-300">Knobeln, Daten entdecken und nebenbei programmieren lernen – in kleinen Häppchen bis zum Hackathon.</p>
        </header>

        <Section icon={Gift} title="Was ist die Quest?">
          <p>Die HackTheRied Quest ist unser Weihnachtsgeschenk an die Community. Inspiriert von Advent of Code öffnet alle zwei Tage um 14 Uhr eine neue Quest – vom 24. Dezember 2026 bis zum Hackathon am 18. Februar 2027. Insgesamt sind es 29 Quests.</p>
          <p>Jede Quest erklärt dir ein Thema rund um Daten, Sensoren, Schnittstellen und Code aus dem Hessischen Ried und endet mit einem Auftrag. Am Ende steht genau eine Antwort, zum Beispiel eine Zahl, ein Wort oder eine Kennung.</p>
        </Section>

        <Section icon={CalendarDays} title="Ablauf">
          <ol className="list-decimal space-y-2 pl-6 marker:text-emerald-400">
            <li>Öffne die <Link href="/quest" className={linkClass}>Quest-Übersicht</Link> und wähle eine offene Quest.</li>
            <li>Lies die Erklärung und erledige den Auftrag. Lesen kannst du jede offene Quest auch ohne Anmeldung.</li>
            <li>Melde dich mit deiner E-Mail-Adresse an – ohne Passwort – und tippe deine Antwort ein. Achte auf das angegebene Format.</li>
            <li>Falsch? Kein Problem: Du kannst es noch einmal versuchen. Nach mehreren falschen Antworten kurz hintereinander musst du ein bisschen warten. Hängst du fest, hilft oft der Tipp.</li>
            <li>Richtig? Dann bekommt die Quest in der Übersicht ein Häkchen. Ältere Quests bleiben offen, du kannst also jederzeit einsteigen und nachholen.</li>
          </ol>
        </Section>

        <Section icon={Globe} title="Was brauchst du?">
          <p>Nur einen Browser – auf dem Handy, Tablet oder Computer. Du musst nichts installieren und brauchst keine Vorkenntnisse. Alles Nötige erklären wir in der jeweiligen Quest.</p>
        </Section>

        <Section icon={Bot} title="KI-Hilfe ist ausdrücklich erlaubt">
          <p>Es geht ums Lernen, nicht ums Gewinnen. Du darfst ChatGPT, Claude, Gemini oder andere KI-Assistenten nutzen, Freunde fragen oder gemeinsam knobeln. Am meisten lernst du, wenn du verstehst, was die KI dir vorschlägt.</p>
          <p>Einige Quests nutzen unseren MCP-Server. Damit kann ein KI-Assistent direkt in den offenen Daten von HackTheRied nachschauen. Dafür reicht Claude im kostenlosen Tarif: Dort kannst du einen eigenen Connector hinzufügen.</p>
          <ol className="list-decimal space-y-1.5 pl-6 marker:text-emerald-400">
            <li>Öffne in Claude die <strong className="text-slate-100">Einstellungen → Connectors</strong>.</li>
            <li>Wähle <strong className="text-slate-100">„Add custom connector“</strong>.</li>
            <li>Gib als URL <code className="break-all rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[0.9em] text-emerald-200">{MCP_URL}</code> ein und speichere.</li>
          </ol>
          <p className="text-sm text-slate-400">Der MCP-Server ist öffentlich, braucht keine Anmeldung und kann nur lesen. Mehr dazu unter <Link href="/daten" className={linkClass}>Daten, API &amp; MCP</Link>.</p>
        </Section>

        <Section icon={ShieldCheck} title="Datenschutz in Kürze">
          <p>Für die Quest speichern wir deine E-Mail-Adresse, wann du welche Quest gelöst hast, wie viele Versuche du gebraucht hast und falsche Antworten, damit wir die Rätsel verbessern können. Ein technisch notwendiges Cookie hält dich angemeldet. Mit der Anmeldung nehmen wir dich in den HackTheRied-Newsletter auf; du kannst dich jederzeit abmelden.</p>
          <p>Alle Details stehen in der <Link href="/datenschutz" className={linkClass}>Datenschutzerklärung</Link>.</p>
        </Section>

        <Section icon={Mail} title="Fragen oder Probleme?">
          <p>Schreib uns an <a href="mailto:info@kamue.me" className={linkClass}>info@kamue.me</a>. Wenn eine Quest einen Fehler hat, freuen wir uns besonders über deine Nachricht.</p>
        </Section>

        <div className="flex flex-wrap gap-3 pt-2">
          <Link href="/quest" className="inline-flex min-h-11 items-center gap-2 rounded-xl bg-emerald-500 px-5 py-3 text-sm font-bold text-slate-950 hover:bg-emerald-400">Zur Quest <ArrowRight className="size-4" aria-hidden="true" /></Link>
          <Link href="/hackathon" className="inline-flex min-h-11 items-center gap-2 rounded-xl border border-slate-700 px-5 py-3 text-sm font-semibold text-slate-200 hover:border-emerald-500/50"><Users className="size-4" aria-hidden="true" /> Zum Hackathon anmelden</Link>
        </div>
      </main>
      <SiteFooter />
    </div>
  );
}
