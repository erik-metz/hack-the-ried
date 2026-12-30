import type { Metadata } from "next";
import Link from "next/link";
import SiteFooter from "../components/SiteFooter";
import SiteHeader from "../components/SiteHeader";

export const metadata: Metadata = {
  title: "Datenschutz | HackTheRied",
  description: "Informationen zur Verarbeitung personenbezogener Daten auf HackTheRied.",
};

const updatedAt = "19. Dezember 2026";

export default function DatenschutzPage() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <SiteHeader />
      <main className="flex-1 mx-auto w-full max-w-4xl px-4 py-10 sm:px-6 sm:py-14 lg:px-8">
        <article className="space-y-10">
          <header className="space-y-3">
            <p className="text-sm font-medium text-emerald-400">Stand: {updatedAt}</p>
            <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">Datenschutzerklärung</h1>
            <p className="text-slate-300">Hier erklären wir, welche personenbezogenen Daten beim Besuch von HackTheRied, bei einer Newsletter-Anmeldung, einer Workshop-Vormerkung, der Teilnahme an der HackTheRied Quest, der Anmeldung zum Hackathon und bei Aufrufen unserer Marketing-QR-Codes verarbeitet werden.</p>
          </header>

          <section className="space-y-3">
            <h2 className="text-xl font-semibold">Verantwortliche Stelle und Kontakt</h2>
            <p className="text-slate-300 leading-relaxed">HackTheRied ist eine ehrenamtliche Bürgerinitiative ohne kommerzielle Absicht. Verantwortlich und Ansprechpartner für Datenschutzanfragen ist Erik Metz, c/o KAMÜ – Kultur am Übergang, Industriestraße 11, 68642 Bürstadt.</p>
            <p><a className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="mailto:info@kamue.me">info@kamue.me</a></p>
          </section>

          <section className="space-y-3">
            <h2 className="text-xl font-semibold">Newsletter-Anmeldung</h2>
            <p className="text-slate-300 leading-relaxed">Wenn du dich über das Formular anmeldest, verarbeiten wir deine E-Mail-Adresse, den Zeitpunkt deiner Anmeldung und die Fassung des Einwilligungstextes. Wir nutzen diese Angaben ausschließlich, um dir gelegentlich Neuigkeiten, Daten und Hinweise zu Workshops und Aktionen von HackTheRied per E-Mail zu schicken. Die Rechtsgrundlage ist deine Einwilligung (Art. 6 Abs. 1 lit. a DSGVO).</p>
            <p className="text-slate-300 leading-relaxed">Deine Anmeldung wird in der Projektdatenbank auf unserem Server gespeichert, solange du den Newsletter abonniert hast. Es wird keine Bestätigungsmail versendet. Der Newsletter wird zunächst von Hand verschickt; dabei verwenden wir die Blindkopie (BCC), damit Empfängerinnen und Empfänger die Adressen anderer Personen nicht sehen.</p>
            <p className="text-slate-300 leading-relaxed">Du kannst deine Einwilligung jederzeit widerrufen, indem du auf eine Newsletter-E-Mail antwortest oder an <a className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="mailto:info@kamue.me">info@kamue.me</a> schreibst. Wir entfernen deine Adresse dann aus dem aktiven Verteiler. Die Adresse wird gelöscht, wenn du den Newsletter abbestellst.</p>
          </section>

          <section className="space-y-3">
            <h2 className="text-xl font-semibold">Vormerkung für den Sensor-Bau-Workshop</h2>
            <p className="text-slate-300 leading-relaxed">Wenn du dich für einen Sensor-Bau-Workshop vormerkst, speichern wir deine E-Mail-Adresse sowie optional deinen Namen, Wohnort und Interessenschwerpunkt in unserer Projektdatenbank. Wir verwenden diese Angaben ausschließlich, um dich über Termine und Bausätze des Sensor-Bau-Workshops zu informieren. Es wird keine automatische Bestätigungsmail versendet. Die Verarbeitung erfolgt auf Grundlage deiner Einwilligung (Art. 6 Abs. 1 lit. a DSGVO).</p>
            <p className="text-slate-300 leading-relaxed">Du kannst deine Einwilligung jederzeit widerrufen und die Löschung deiner Angaben verlangen, indem du an <a className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="mailto:info@kamue.me">info@kamue.me</a> schreibst. Wir löschen deine Vormerkung dann aus der aktiven Liste.</p>
          </section>

          <section className="space-y-3">
            <h2 className="text-xl font-semibold">HackTheRied Quest</h2>
            <p className="text-slate-300 leading-relaxed">Wenn du dich für die <Link className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="/quest">HackTheRied Quest</Link> anmeldest, speichern wir deine E-Mail-Adresse, den Zeitpunkt deiner Anmeldung, deine Bestätigung, dass du mindestens 16 Jahre alt bist oder deine Eltern einverstanden sind, und den Zeitpunkt deines letzten Besuchs. Während der Quest speichern wir, wann du welche Quest gelöst hast, wie viele Versuche du dafür gebraucht hast und den Zeitpunkt jedes Versuchs. Falsche Antworten speichern wir in vereinheitlichter Form (höchstens 200 Zeichen), damit wir erkennen, wo ein Rätsel missverständlich ist, und die Quests verbessern können. Es wird kein Passwort und keine Bestätigungsmail verwendet. Die Verarbeitung erfolgt auf Grundlage deiner Einwilligung (Art. 6 Abs. 1 lit. a DSGVO).</p>
            <p className="text-slate-300 leading-relaxed">Damit du angemeldet bleibst, setzen wir das Cookie <code className="rounded bg-slate-800 px-1.5 py-0.5 text-sm">htr_quest</code>. Es enthält nur eine zufällige Sitzungskennung, ist für die Anmeldung technisch notwendig, für Skripte im Browser nicht lesbar und wird nach 180 Tagen oder beim Abmelden gelöscht. Auf dem Server speichern wir nur einen Hashwert dieser Kennung.</p>
            <p className="text-slate-300 leading-relaxed">Mit der Anmeldung zur Quest nehmen wir deine E-Mail-Adresse außerdem in den HackTheRied-Newsletter auf. Wenn du dich früher schon vom Newsletter abgemeldet hast, bleibt es dabei. Du kannst den Newsletter jederzeit abbestellen und die Löschung deiner Quest-Daten verlangen, indem du an <a className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="mailto:info@kamue.me">info@kamue.me</a> schreibst.</p>
          </section>

          <section className="space-y-3">
            <h2 className="text-xl font-semibold">E-Mail-Begleitung zur Quest</h2>
            <p className="text-slate-300 leading-relaxed">Während der Quest schicken wir dir gelegentlich E-Mails: eine Willkommensmail nach der Anmeldung, kurze Hinweise im Lauf der Quest und zum Hackathon, einen Tipp, wenn du bei einer Quest mehrmals hängen bleibst, und eine Erinnerung nach einer längeren Pause. Außer der Willkommensmail bekommst du höchstens eine Mail innerhalb von fünf Tagen. Dafür verwenden wir deine E-Mail-Adresse und deinen Quest-Fortschritt (zum Beispiel gelöste und offene Quests) sowie, ob du zum Hackathon angemeldet bist und welche Team-Angabe du gemacht hast, damit die Mail zu deinem Stand passt. Wir protokollieren, welche Mail wann an dich gegangen ist, damit niemand eine Mail doppelt bekommt. Die Verarbeitung erfolgt im Rahmen deiner Quest-Teilnahme auf Grundlage deiner Einwilligung (Art. 6 Abs. 1 lit. a DSGVO).</p>
            <p className="text-slate-300 leading-relaxed">Für den Versand nutzen wir den Dienst Resend (Resend, Inc., USA) als Auftragsverarbeiter. Die Mails werden über die EU-Region von Resend in Irland verschickt; dafür erhält Resend deine E-Mail-Adresse und den Inhalt der Mail. Resend meldet uns Zustellereignisse wie „zugestellt“, „unzustellbar“ oder „als Spam markiert“. Diese Ereignisse speichern wir, um unzustellbare Adressen und Adressen mit einer Spam-Beschwerde für weitere Quest-Mails zu sperren. Die Mails enthalten keine Zählpixel.</p>
            <p className="text-slate-300 leading-relaxed">Du kannst die Quest-Mails jederzeit abbestellen: über den Abmeldelink in jeder Mail oder per Mail an <a className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="mailto:info@kamue.me">info@kamue.me</a>. Die Quest kannst du danach weiterspielen; der HackTheRied-Newsletter wird davon getrennt abbestellt.</p>
            <p className="text-slate-300 leading-relaxed">Jede teilnehmende Person bekommt einen persönlichen Einladungscode für einen Link wie <code className="rounded bg-slate-800 px-1.5 py-0.5 text-sm">/quest?von=…</code>. Wenn du einen solchen Link öffnest, merkt sich dein Browser den Code für 30 Tage im lokalen Speicher und im Cookie <code className="rounded bg-slate-800 px-1.5 py-0.5 text-sm">htr_ref</code>, damit er bei deiner Quest-Anmeldung mitgeschickt werden kann; nach der Anmeldung wird er dort gelöscht. Wir speichern dann, über wessen Link du zur Quest gekommen bist. Diese Zuordnung sieht nur das HackTheRied-Team; die einladende Person sieht nur die Anzahl der Leute, die über ihren Link dabei sind, aber keine Namen oder Adressen.</p>
          </section>

          <section className="space-y-3">
            <h2 className="text-xl font-semibold">Anmeldung zum Hackathon</h2>
            <p className="text-slate-300 leading-relaxed">Wenn du dich zum <Link className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="/hackathon">Hackathon</Link> anmeldest, speichern wir deinen Namen, deine E-Mail-Adresse, dein Alter, optional deine Schule oder Organisation, deine Essenswünsche oder Allergien und deine Team-Angabe (Team vorhanden mit Teamname, Team gesucht oder allein), die gewählten Teilnahmetage, bei Minderjährigen die Bestätigung des Einverständnisses der Eltern sowie die Zeitpunkte der Anmeldung und letzten Änderung. Wir verwenden diese Angaben ausschließlich für die Organisation des Hackathons, insbesondere für die Planung von Räumen und Verpflegung, und um dich über den Ablauf zu informieren. Die Verarbeitung erfolgt auf Grundlage deiner Einwilligung (Art. 6 Abs. 1 lit. a DSGVO).</p>
            <p className="text-slate-300 leading-relaxed">Mit der Anmeldung nehmen wir deine E-Mail-Adresse außerdem in den HackTheRied-Newsletter auf; du kannst ihn jederzeit abbestellen. Du kannst deine Anmeldung jederzeit zurückziehen und die Löschung deiner Angaben verlangen, indem du an <a className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="mailto:info@kamue.me">info@kamue.me</a> schreibst.</p>
          </section>

          <section className="space-y-3">
            <h2 className="text-xl font-semibold">Marketing-QR-Codes</h2>
            <p className="text-slate-300 leading-relaxed">Wenn du einen Marketing-QR-Code aufrufst, speichern wir den Zeitpunkt, die Kennung des QR-Codes, den Referrer-Host, die Browserkennung (User-Agent) und gegebenenfalls ausgewählte Kampagnenparameter (UTM). Wir speichern für diese Auswertung keine IP-Adresse. Die öffentlichen Statistiken im <a className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="/branding">Markenportal</a> zeigen ausschließlich Summen: tägliche Scans je QR-Code und die Gesamtzahl automatischer und unklarer Aufrufe. Ob ein Aufruf vermutlich von einer Person oder einem Bot stammt, schätzen wir anhand von Browserkennung, Referrer-Host und zeitlicher Abfolge der Aufrufe. Die Ereignisdaten liegen auf unserem Projektserver und dienen der Auswertung und Verbesserung unserer Öffentlichkeitsarbeit.</p>
          </section>

          <section className="space-y-3">
            <h2 className="text-xl font-semibold">Hosting und technische Zugriffsdaten</h2>
            <p className="text-slate-300 leading-relaxed">Die Website wird auf Vercel gehostet. Die Datenbank für Newsletter-Anmeldungen, Workshop-Vormerkungen, die Quest (einschließlich des Versandprotokolls der Quest-Mails) und Hackathon-Anmeldungen sowie die API laufen auf einem von uns betriebenen VPS. Beim Aufruf einer Website werden technisch notwendige Verbindungsdaten verarbeitet, insbesondere IP-Adresse, Zeitpunkt, angefragte Seite und Angaben zum Browser. Diese Verarbeitung ist erforderlich, um die Website auszuliefern, Stabilität und Sicherheit zu gewährleisten und Störungen zu untersuchen.</p>
          </section>

          <section className="space-y-3">
            <h2 className="text-xl font-semibold">Karten und externe Inhalte</h2>
            <p className="text-slate-300 leading-relaxed">Auf einzelnen Kartenseiten laden wir Kartenkacheln von OpenStreetMap-Servern. Beim Aufruf dieser Karten werden Verbindungsdaten an OpenStreetMap übertragen. Mehr Informationen stehen in der <a className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="https://osmfoundation.org/wiki/Privacy_Policy" target="_blank" rel="noreferrer">Datenschutzerklärung der OpenStreetMap Foundation</a>.</p>
          </section>

          <section className="space-y-3">
            <h2 className="text-xl font-semibold">Deine Rechte</h2>
            <p className="text-slate-300 leading-relaxed">Du kannst Auskunft über deine personenbezogenen Daten sowie deren Berichtigung oder Löschung verlangen. Außerdem kannst du unter den gesetzlichen Voraussetzungen die Verarbeitung einschränken lassen, der Verarbeitung widersprechen, die Übertragbarkeit deiner Daten verlangen oder eine erteilte Einwilligung widerrufen. Schreibe dazu an <a className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="mailto:info@kamue.me">info@kamue.me</a>. Du hast außerdem das Recht, dich bei einer Datenschutz-Aufsichtsbehörde zu beschweren, in Hessen beim <a className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200" href="https://datenschutz.hessen.de/service/beschwerde-uebermitteln" target="_blank" rel="noreferrer">Hessischen Beauftragten für Datenschutz und Informationsfreiheit</a>.</p>
          </section>

          <p className="border-t border-slate-800 pt-6 text-sm text-slate-400">Stand dieser Datenschutzerklärung: {updatedAt}.</p>
        </article>
      </main>
      <SiteFooter />
    </div>
  );
}
