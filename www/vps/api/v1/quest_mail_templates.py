"""Texts of the HackTheRied Quest companion mails (German, informal "du").

One function per mail and segment returns ``{"subject", "html", "text"}``. All
values from the context are HTML-escaped by ``compose``; templates only build
plain-text blocks. Texts never name quests that are not unlocked yet: they
mention numbers and release dates of upcoming quests, never their titles.
"""

import html
from dataclasses import dataclass, field
from datetime import datetime
from urllib.parse import quote
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
GREEN = "#047857"
GREEN_LIGHT = "#ecfdf5"
LOGO_URL = "https://www.hack-the-ried.de/icon.png"
IMPRINT_URL = "https://www.hack-the-ried.de/impressum"
CONTACT = "info@kamue.me"
GREETING = ("Viele Grüße", "Lora & Erik vom HackTheRied-Team")
WEEKDAYS = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")
MONTHS = ("Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember")
HACKATHON_TEXT = "am 18. und 19. Februar 2027 im KAMÜ in Bürstadt"


@dataclass(frozen=True)
class QuestRef:
    number: int
    title: str
    url: str


@dataclass(frozen=True)
class Release:
    number: int
    at: datetime


@dataclass
class MailContext:
    """Per-person values; see quest_mailer.build_context for their meaning."""

    site_url: str
    unsubscribe_url: str
    solved_count: int = 0
    open_count: int = 0
    unsolved_open_numbers: list[int] = field(default_factory=list)
    next_unsolved: QuestRef | None = None
    next_release: Release | None = None
    final_release: Release | None = None
    bausteine_open: int = 0
    bausteine_found: int = 0
    missing_bausteine: list[int] = field(default_factory=list)
    bausteine_locked: int = 0
    referral_link: str = ""
    referred_count: int = 0
    hackathon_registered: bool = False
    team_status: str | None = None
    team_name: str | None = None
    total_solves_all: int = 0
    participants_all: int = 0
    help_quest: QuestRef | None = None
    comeback_round: int = 1

    @property
    def quest_url(self) -> str:
        return f"{self.site_url}/quest"

    @property
    def hackathon_url(self) -> str:
        return f"{self.site_url}/hackathon"


# --- blocks -----------------------------------------------------------------

@dataclass(frozen=True)
class P:
    text: str


@dataclass(frozen=True)
class Bullets:
    items: tuple[str, ...]


@dataclass(frozen=True)
class Button:
    label: str
    url: str


@dataclass(frozen=True)
class Box:
    """Highlighted text to copy, e.g. a link or a message for friends."""
    text: str


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def block_html(block) -> str:
    if isinstance(block, P):
        return f'<p style="margin:0 0 16px;line-height:1.55">{esc(block.text)}</p>'
    if isinstance(block, Bullets):
        items = "".join(f'<li style="margin:0 0 8px">{esc(item)}</li>' for item in block.items)
        return f'<ul style="margin:0 0 16px;padding-left:20px;line-height:1.5">{items}</ul>'
    if isinstance(block, Button):
        return (
            '<p style="margin:8px 0 24px">'
            f'<a href="{esc(block.url)}" style="display:inline-block;background:{GREEN};'
            'color:#ffffff;text-decoration:none;font-weight:bold;padding:12px 20px;'
            f'border-radius:8px">{esc(block.label)}</a></p>'
        )
    if isinstance(block, Box):
        return (
            f'<p style="margin:0 0 16px;padding:12px 14px;background:{GREEN_LIGHT};'
            f'border-left:4px solid {GREEN};border-radius:4px;line-height:1.5;'
            f'white-space:pre-wrap;word-break:break-word">{esc(block.text)}</p>'
        )
    raise TypeError(f"Unknown block {block!r}")


def block_text(block) -> str:
    if isinstance(block, P):
        return block.text
    if isinstance(block, Bullets):
        return "\n".join(f"- {item}" for item in block.items)
    if isinstance(block, Button):
        return f"{block.label}: {block.url}"
    if isinstance(block, Box):
        return block.text
    raise TypeError(f"Unknown block {block!r}")


def compose(ctx: MailContext, subject: str, blocks: list) -> dict:
    """Wrap blocks into the shared layout and return subject, HTML and text."""
    blocks = [P("Hallo!"), *blocks]
    body_html = "".join(block_html(block) for block in blocks)
    footer = ("Du bekommst diese Mail, weil du bei der HackTheRied Quest mitmachst. "
              "Abmelden: ")
    imprint = f"HackTheRied · Kulturzentrum KAMÜ, Bürstadt · Impressum: {IMPRINT_URL}"
    no_reply = f"Antworten auf diese Mail kommen leider nicht an. Fragen? Schreib an {CONTACT}."
    page = f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(subject)}</title></head>
<body style="margin:0;padding:0;background:#f3f4f6;font-family:Arial,Helvetica,sans-serif;color:#1f2937">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f3f4f6">
<tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#ffffff;border-radius:12px;border-top:6px solid {GREEN}">
<tr><td style="padding:24px 24px 8px">
<p style="margin:0 0 20px;font-weight:bold;color:{GREEN};font-size:18px">
<img src="{LOGO_URL}" width="28" height="28" alt="" style="vertical-align:middle;border:0;margin-right:8px">HackTheRied Quest</p>
{body_html}
<p style="margin:0 0 8px;line-height:1.55">{esc(GREETING[0])}<br>{esc(GREETING[1])}</p>
</td></tr>
<tr><td style="padding:16px 24px 24px;font-size:12px;line-height:1.5;color:#6b7280;border-top:1px solid #e5e7eb">
<p style="margin:0 0 8px">{esc(footer)}<a href="{esc(ctx.unsubscribe_url)}" style="color:{GREEN}">{esc(ctx.unsubscribe_url)}</a></p>
<p style="margin:0 0 8px">{esc(no_reply)}</p>
<p style="margin:0">HackTheRied · Kulturzentrum KAMÜ, Bürstadt · Impressum: <a href="{IMPRINT_URL}" style="color:{GREEN}">{IMPRINT_URL}</a></p>
</td></tr></table>
</td></tr></table>
</body></html>"""
    text = "\n\n".join([
        *(block_text(block) for block in blocks),
        "\n".join(GREETING),
        "-- ",
        f"{footer}{ctx.unsubscribe_url}\n{no_reply}\n{imprint}",
    ])
    return {"subject": subject, "html": page, "text": text + "\n"}


# --- phrases ----------------------------------------------------------------

def quests(count: int) -> str:
    return "1 Quest" if count == 1 else f"{count} Quests"


def people(count: int) -> str:
    return "1 Person" if count == 1 else f"{count} Leute"


def number_list(numbers: list[int]) -> str:
    names = [str(n) for n in numbers]
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " und " + names[-1]


def berlin_date(moment: datetime, weekday: bool = True) -> str:
    local = moment.astimezone(BERLIN)
    text = f"{local.day}. {MONTHS[local.month - 1]}"
    time = f"{local.hour}" if local.minute == 0 else f"{local.hour}:{local.minute:02d}"
    prefix = f"{WEEKDAYS[local.weekday()]}, " if weekday else ""
    return f"{prefix}{text}, um {time} Uhr"


def next_button(ctx: MailContext) -> Button:
    if ctx.next_unsolved is not None:
        quest = ctx.next_unsolved
        return Button(f"Weiter mit Quest {quest.number}: {quest.title}", quest.url)
    return Button("Zur Quest-Übersicht", ctx.quest_url)


def release_sentence(ctx: MailContext) -> str:
    if ctx.next_release is None:
        return "Alle Quests sind freigeschaltet."
    release = ctx.next_release
    return (f"Die nächste Quest (Nr. {release.number}) wird am "
            f"{berlin_date(release.at)} freigeschaltet.")


def open_sentence(ctx: MailContext) -> str:
    if not ctx.unsolved_open_numbers:
        return "Du hast alle bisher freigeschalteten Quests gelöst."
    numbers = ctx.unsolved_open_numbers
    label = "Quest" if len(numbers) == 1 else "Quests"
    return f"Noch offen für dich: {label} {number_list(numbers)}."


def bausteine_sentence(ctx: MailContext) -> str:
    if ctx.bausteine_open == 0:
        return "Die ersten Bausteine für das Finale verstecken sich in den kommenden Quests."
    text = (f"Bausteine fürs Finale: Du hast {ctx.bausteine_found} von "
            f"{ctx.bausteine_open} bisher erreichbaren.")
    if ctx.missing_bausteine:
        label = "Quest" if len(ctx.missing_bausteine) == 1 else "Quests"
        text += f" Es fehlen noch die aus {label} {number_list(ctx.missing_bausteine)}."
    else:
        text += " Damit hast du alle, die es bisher gibt."
    if ctx.bausteine_locked:
        more = "kommt noch einer" if ctx.bausteine_locked == 1 else (
            f"kommen noch {ctx.bausteine_locked}")
        text += f" In den nächsten Quests {more} dazu."
    return text


def referral_blocks(ctx: MailContext) -> list:
    if ctx.referred_count > 0:
        return [P(f"Über deinen Link sind schon {people(ctx.referred_count)} dabei – danke!"
                  " Wer noch mitmachen will, kann jederzeit einsteigen:"),
                Box(ctx.referral_link)]
    return [P("Kennst du noch jemanden, dem die Quest Spaß machen könnte? "
              "Einsteigen geht jederzeit, hier ist dein persönlicher Link:"),
            Box(ctx.referral_link)]


def whatsapp_text(ctx: MailContext) -> str:
    return ("Kennst du schon die HackTheRied Quest? Alle zwei Tage ein kleines Rätsel "
            "rund um echte Daten aus dem Ried, ganz ohne Vorkenntnisse. Ich mache mit – "
            f"mach doch auch mit: {ctx.referral_link}")


def whatsapp_url(ctx: MailContext) -> str:
    return "https://wa.me/?text=" + quote(whatsapp_text(ctx), safe="")


def final_sentence(ctx: MailContext) -> str:
    if ctx.final_release is None:
        return "Die Finale-Quest kommt am 18. Februar um 14 Uhr."
    release = ctx.final_release
    return f"Die Finale-Quest (Nr. {release.number}) kommt am {berlin_date(release.at)}."


# --- welcome ----------------------------------------------------------------

def welcome(ctx: MailContext) -> dict:
    return compose(ctx, "Willkommen bei der HackTheRied Quest!", [
        P("Schön, dass du bei der HackTheRied Quest dabei bist! Hier kommt kurz, "
          "wie alles läuft:"),
        Bullets((
            ("Alle zwei Tage um 14 Uhr wird eine neue Quest freigeschaltet – "
             "bis zum Hackathon im Februar."),
            "Alles bleibt offen: Du kannst jede Quest lösen, wann es dir passt.",
            "Kommst du nicht weiter, hilft dir der Tipp-Knopf bei jeder Quest.",
            "KI ist erlaubt – frag ruhig einen Chatbot, wenn du hängst.",
            ("Nach manchen Quests bekommst du einen Baustein. Schreib dir die Bausteine "
             "auf, du brauchst sie für das Finale."),
        )),
        P("Am besten legst du gleich los:"),
        next_button(ctx),
        P("Viel Spaß beim Knobeln!"),
    ])


# --- w1-share ---------------------------------------------------------------

def w1_share(ctx: MailContext) -> dict:
    return compose(ctx, "Gefällt's dir? Sag's weiter!", [
        P(f"Du hast schon {quests(ctx.solved_count)} der HackTheRied Quest gelöst – "
          "danke, dass du so schön mitmachst!"),
        P("Wir haben eine kleine Bitte: Kennst du Leute, die Lust auf IT, Daten oder "
          "Digitalisierung haben? Freunde, deine Klasse, Leute aus dem Verein oder aus "
          "der Familie? Erzähl ihnen von der Quest! Einsteigen geht jederzeit, alle "
          "Quests bleiben offen."),
        P("Das ist dein persönlicher Einladungslink:"),
        Box(ctx.referral_link),
        P("Und hier ein fertiger Text zum Kopieren, zum Beispiel für WhatsApp:"),
        Box(whatsapp_text(ctx)),
        Button("Per WhatsApp teilen", whatsapp_url(ctx)),
        P("Danke, dass du die Quest weiterträgst!"),
    ])


# --- w2-firstweek -----------------------------------------------------------

def w2_firstweek_all(ctx: MailContext) -> dict:
    return compose(ctx, "Eine Woche Quest – alles gelöst!", [
        P(f"Die erste Woche der HackTheRied Quest ist vorbei, und du hast alle "
          f"{quests(ctx.open_count)} gelöst, die bisher freigeschaltet sind. Richtig stark!"),
        P(release_sentence(ctx) + " Bis dahin kannst du in Ruhe durchatmen – "
          "oder in der Übersicht schauen, was du dir notiert hast."),
        P("Denk daran, deine Bausteine aufzuschreiben. Du brauchst sie für das Finale. "
          "Und falls du Lust hast: Erzähl Freunden, Familie oder deiner Klasse von der "
          "Quest – einsteigen kann man jederzeit."),
        Button("Zur Quest-Übersicht", ctx.quest_url),
        P("Danke, dass du so begeistert dabei bist! Wir freuen uns auf die nächsten "
          "Wochen mit dir."),
    ])


def w2_firstweek_some(ctx: MailContext) -> dict:
    return compose(ctx, "Eine Woche Quest – so geht's weiter", [
        P(f"Die erste Woche der HackTheRied Quest ist vorbei. Du hast schon "
          f"{quests(ctx.solved_count)} von {ctx.open_count} gelöst – schön, dass du dabei bist!"),
        P(open_sentence(ctx) + " Keine Eile: Alles bleibt offen, du kannst jede Quest "
          "lösen, wann es dir passt."),
        P("Kommst du nicht weiter? Der Tipp-Knopf bei jeder Quest hilft, und KI ist "
          "ausdrücklich erlaubt."),
        next_button(ctx),
        P(release_sentence(ctx) + " Schreib dir unterwegs die Bausteine auf, die du "
          "nach manchen Quests bekommst – du brauchst sie für das Finale."),
    ])


def w2_firstweek_none(ctx: MailContext) -> dict:
    return compose(ctx, "Quest 1 dauert nur 5 Minuten", [
        P("Du hast dich bei der HackTheRied Quest angemeldet – super! Vielleicht hat dir "
          "über die Feiertage einfach die Zeit gefehlt. Kein Problem: Alles bleibt offen."),
        P("Unser Tipp: Fang mit Quest 1 an. Sie dauert ungefähr 5 Minuten, und du "
          "brauchst nur deinen Browser. Vorkenntnisse sind nicht nötig."),
        P("Wenn du hängst, hilft der Tipp-Knopf. Und KI darfst du auch benutzen."),
        next_button(ctx),
        P(f"Inzwischen sind {quests(ctx.open_count)} freigeschaltet. Du kannst sie in "
          "deinem Tempo nachholen – ganz ohne Druck. Viele fangen mit einer Quest an und "
          "merken dann, dass es richtig Spaß macht. Probier es einfach aus!"),
    ])


# --- w3-website -------------------------------------------------------------

def w3_website_ontrack(ctx: MailContext) -> dict:
    return compose(ctx, "Die Quest geht weiter – du bist super dabei", [
        P(f"Du hast schon {quests(ctx.solved_count)} von {ctx.open_count} gelöst. "
          "Klasse, wie du dranbleibst!"),
        P(open_sentence(ctx) + " " + release_sentence(ctx)),
        next_button(ctx),
        *referral_blocks(ctx),
        P("Weiter viel Spaß beim Knobeln! Und denk an deine Bausteine – schreib sie "
          "dir auf, sobald du einen bekommst."),
    ])


def w3_website_behind(ctx: MailContext) -> dict:
    return compose(ctx, "Alles bleibt offen – hol in Ruhe auf", [
        P(f"Du hast schon {quests(ctx.solved_count)} von {ctx.open_count} gelöst. "
          "Ein paar warten noch auf dich – und das ist völlig in Ordnung."),
        P("Alles bleibt offen, bis zum Schluss. Hol in Ruhe auf, wann es dir passt. "
          + open_sentence(ctx)),
        P("Kommst du nicht weiter, hilft dir der Tipp-Knopf bei jeder Quest, und KI ist "
          "ausdrücklich erlaubt. Manchmal reicht schon ein frischer Blick am nächsten Tag."),
        next_button(ctx),
        *referral_blocks(ctx),
    ])


def w3_website_none(ctx: MailContext) -> dict:
    return compose(ctx, "Noch nicht angefangen? Quest 1 wartet auf dich", [
        P("Du bist bei der HackTheRied Quest angemeldet, hast aber noch keine Quest "
          f"gelöst. Inzwischen sind {quests(ctx.open_count)} freigeschaltet – und "
          "alle bleiben offen."),
        P("Quest 1 dauert nur ein paar Minuten und braucht keine Vorkenntnisse. "
          "Der Tipp-Knopf hilft, und KI ist erlaubt. Du brauchst nur deinen Browser – "
          "und vielleicht eine Tasse Tee."),
        next_button(ctx),
        *referral_blocks(ctx),
        P("Wir freuen uns, wenn du einsteigst!"),
    ])


# --- w4-halftime ------------------------------------------------------------

def w4_halftime_ontrack(ctx: MailContext) -> dict:
    return compose(ctx, "Halbzeit!", [
        P("Die HackTheRied Quest hat Halbzeit! Du hast schon "
          f"{quests(ctx.solved_count)} von {ctx.open_count} gelöst – großartig."),
        P(bausteine_sentence(ctx)),
        P(release_sentence(ctx) + " Bis zum Finale im Februar kommen noch einige "
          "spannende Quests."),
        next_button(ctx),
        P("Danke, dass du so konsequent dabei bist! Wenn dir die Quest gefällt, erzähl "
          "gern anderen davon – einsteigen kann man jederzeit."),
    ])


def w4_halftime_behind(ctx: MailContext) -> dict:
    return compose(ctx, "Halbzeit! Alles bleibt offen", [
        P("Die HackTheRied Quest hat Halbzeit! Du hast schon "
          f"{quests(ctx.solved_count)} von {ctx.open_count} gelöst."),
        P(open_sentence(ctx) + " Alles bleibt offen – du kannst in Ruhe aufholen."),
        P(bausteine_sentence(ctx)),
        next_button(ctx),
        P("Kommst du nicht weiter, hilft der Tipp-Knopf, und KI ist erlaubt. "
          "Viel Spaß beim Aufholen!"),
    ])


def w4_halftime_none(ctx: MailContext) -> dict:
    return compose(ctx, "Halbzeit – steig jetzt noch ein!", [
        P("Die HackTheRied Quest hat Halbzeit, und es ist noch nicht zu spät: Alle "
          f"{quests(ctx.open_count)} bleiben offen, du kannst jederzeit einsteigen."),
        P("Fang einfach mit Quest 1 an. Sie dauert nur ein paar Minuten, du brauchst "
          "nur deinen Browser, und KI darfst du auch benutzen."),
        next_button(ctx),
        P("Kommst du nicht weiter, hilft der Tipp-Knopf bei jeder Quest. Und nach "
          "manchen Quests bekommst du einen Baustein – schreib ihn dir auf, du brauchst "
          "ihn für das Finale im Februar."),
        P("Wir freuen uns, wenn du dabei bist!"),
    ])


# --- w5-backstage -----------------------------------------------------------

def backstage_blocks() -> list:
    return [
        P("Ab jetzt schauen wir auch hinter die Kulissen: In den nächsten Quests geht "
          "es auch um den Code, mit dem das Projekt HackTheRied läuft. Keine Sorge, "
          "Programmieren musst du dafür nicht können."),
        P("Außerdem wird es einen Workshop geben, in dem wir gemeinsam Sensorboxen "
          "bauen. Details folgen über den Newsletter."),
    ]


def w5_backstage_ontrack(ctx: MailContext) -> dict:
    return compose(ctx, "Blick hinter die Kulissen", [
        P(f"Du hast schon {quests(ctx.solved_count)} von {ctx.open_count} gelöst – "
          "stark!"),
        *backstage_blocks(),
        next_button(ctx),
        P(release_sentence(ctx) + " Viel Spaß beim Blick hinter die Kulissen!"),
    ])


def w5_backstage_behind(ctx: MailContext) -> dict:
    return compose(ctx, "Blick hinter die Kulissen", [
        P(f"Du hast schon {quests(ctx.solved_count)} von {ctx.open_count} gelöst. "
          + open_sentence(ctx) + " Alles bleibt offen."),
        *backstage_blocks(),
        next_button(ctx),
        P("Der Tipp-Knopf hilft, wenn du hängst. Viel Spaß!"),
    ])


def w5_backstage_none(ctx: MailContext) -> dict:
    return compose(ctx, "Blick hinter die Kulissen – und Quest 1 wartet", [
        P("Du hast bei der HackTheRied Quest noch keine Quest gelöst. Das macht nichts: "
          "Alles bleibt offen, und Quest 1 ist in ein paar Minuten geschafft."),
        *backstage_blocks(),
        next_button(ctx),
    ])


# --- w6-hackathon -----------------------------------------------------------

def w6_hackathon_registered(ctx: MailContext) -> dict:
    return compose(ctx, "Schön, dass du zum Hackathon kommst!", [
        P(f"Du bist für den HackTheRied-Hackathon {HACKATHON_TEXT} angemeldet. "
          "Wir freuen uns sehr auf dich!"),
        P("Zu zweit oder zu dritt macht es noch mehr Spaß: Bring doch jemanden mit! "
          "Wer sich über deinen Link anmeldet, kann auch gleich bei der Quest einsteigen:"),
        Box(ctx.referral_link),
        P("Uhrzeit und weitere Details folgen über den Newsletter. Bis dahin geht die "
          "Quest weiter: " + open_sentence(ctx)),
        next_button(ctx),
        P("Bis bald im KAMÜ!"),
    ])


def w6_hackathon_not_registered(ctx: MailContext) -> dict:
    return compose(ctx, "Komm zum HackTheRied-Hackathon!", [
        P(f"Die Quest endet mit dem HackTheRied-Hackathon {HACKATHON_TEXT} – und dazu "
          "laden wir dich herzlich ein!"),
        P("Beim Hackathon tüfteln wir gemeinsam an Ideen mit den Daten aus dem Ried. "
          "Vorkenntnisse brauchst du keine, Neugier reicht völlig. Du kannst allein "
          "kommen oder mit Freunden."),
        Button("Jetzt zum Hackathon anmelden", ctx.hackathon_url),
        P("Uhrzeit und weitere Details folgen über den Newsletter. Und bis dahin geht "
          "die Quest weiter: " + open_sentence(ctx)),
    ])


# --- w7-team ----------------------------------------------------------------

def w7_team_has(ctx: MailContext) -> dict:
    name = ctx.team_name
    team = f"Dein Team heißt „{name}“ – stimmt das noch?" if name else (
        "Du hast angegeben, dass du schon ein Team hast. Hat es schon einen Namen?")
    return compose(ctx, "Dein Team für den Hackathon", [
        P(f"Du bist für den HackTheRied-Hackathon {HACKATHON_TEXT} angemeldet und "
          "kommst mit Team. Super!"),
        P(team + " Änderungen kannst du jederzeit über das Anmeldeformular eintragen."),
        P("Wichtig: Jedes Teammitglied meldet sich bitte einzeln an, damit wir genug "
          "Plätze, Essen und Getränke einplanen können."),
        Button("Zum Anmeldeformular", ctx.hackathon_url),
        P("Uhrzeit und weitere Details zum Ablauf folgen über den Newsletter. Bis dahin "
          "geht die Quest weiter – sammelt fleißig Bausteine. Wir freuen uns auf euch!"),
    ])


def w7_team_looking(ctx: MailContext) -> dict:
    return compose(ctx, "Du suchst ein Team? Wir bringen euch zusammen", [
        P(f"Du bist für den HackTheRied-Hackathon {HACKATHON_TEXT} angemeldet und "
          "suchst noch ein Team. Das ist überhaupt kein Problem!"),
        P("Wir bringen euch zusammen: Zu Beginn des Hackathons lernen sich alle kennen, "
          "und wer noch ein Team sucht, findet dort Leute mit ähnlichen Ideen."),
        P("Wenn du schon jemanden kennst, der mitmachen will, schick ihm oder ihr "
          "deinen Link:"),
        Box(ctx.referral_link),
        Button("Infos zum Hackathon", ctx.hackathon_url),
        P("Uhrzeit und Details folgen über den Newsletter. Wir freuen uns auf dich!"),
    ])


def w7_team_solo(ctx: MailContext) -> dict:
    return compose(ctx, "Allein zum Hackathon? Auch super!", [
        P(f"Du bist für den HackTheRied-Hackathon {HACKATHON_TEXT} angemeldet und "
          "möchtest allein mitmachen. Auch super!"),
        P("Teams bilden sich beim Hackathon oft ganz spontan. Falls du doch Lust auf "
          "ein Team bekommst, kannst du das im Anmeldeformular angeben – dann bringen "
          "wir dich mit anderen zusammen."),
        Button("Zum Anmeldeformular", ctx.hackathon_url),
        P("Uhrzeit und weitere Details folgen über den Newsletter. Bis dahin geht die "
          "Quest weiter – viel Spaß beim Bausteine-Sammeln. Wir freuen uns auf dich!"),
    ])


def w7_team_unknown(ctx: MailContext) -> dict:
    return compose(ctx, "Mit Team oder allein? Beides ist super", [
        P(f"Du bist für den HackTheRied-Hackathon {HACKATHON_TEXT} angemeldet – "
          "schön, dass du dabei bist!"),
        P("Du kannst allein kommen oder mit Team, beides ist super. Teams bilden sich "
          "oft spontan vor Ort. Im Anmeldeformular kannst du jetzt angeben, ob du schon "
          "ein Team hast oder noch eins suchst – dann können wir besser planen."),
        Button("Zum Anmeldeformular", ctx.hackathon_url),
        P("Uhrzeit und weitere Details folgen über den Newsletter. Bis bald im KAMÜ!"),
    ])


def w7_team_not_registered(ctx: MailContext) -> dict:
    return compose(ctx, "Deine Bausteine und der Hackathon", [
        P(bausteine_sentence(ctx)),
        P(open_sentence(ctx) + " Alles bleibt offen."),
        next_button(ctx),
        P(f"Die Quest endet mit dem HackTheRied-Hackathon {HACKATHON_TEXT}. "
          "Vorkenntnisse brauchst du keine, und du kannst allein oder mit Team kommen. "
          "Melde dich gern an!"),
        Button("Zum Hackathon anmelden", ctx.hackathon_url),
    ])


# --- w8-endspurt ------------------------------------------------------------

def endspurt_blocks(ctx: MailContext) -> list:
    return [
        P("Endspurt bei der HackTheRied Quest! Nur noch wenige Quests, dann kommt "
          "das Finale."),
        P(bausteine_sentence(ctx)),
        P(open_sentence(ctx) + " Jetzt ist ein guter Moment, offene Quests "
          "nachzuholen und deine Bausteine zu sammeln."),
        next_button(ctx),
    ]


def w8_endspurt_registered(ctx: MailContext) -> dict:
    return compose(ctx, "Endspurt!", [
        *endspurt_blocks(ctx),
        P(f"Wir sehen uns beim Hackathon {HACKATHON_TEXT} – wir freuen uns auf dich!"),
    ])


def w8_endspurt_not_registered(ctx: MailContext) -> dict:
    return compose(ctx, "Endspurt – und letzte Chance für den Hackathon", [
        *endspurt_blocks(ctx),
        P(f"Und zum Schluss der HackTheRied-Hackathon {HACKATHON_TEXT}: Noch kannst "
          "du dich anmelden. Vorkenntnisse brauchst du keine."),
        Button("Zum Hackathon anmelden", ctx.hackathon_url),
    ])


# --- w9-finale --------------------------------------------------------------

def finale_blocks(ctx: MailContext) -> list:
    return [
        P("Übermorgen ist Finale! " + final_sentence(ctx) + " Dafür brauchst du deine "
          "Bausteine – schau am besten jetzt nach, ob du alle beisammen hast."),
        P(bausteine_sentence(ctx)),
        next_button(ctx),
    ]


def w9_finale_registered(ctx: MailContext) -> dict:
    return compose(ctx, "Übermorgen ist Finale", [
        *finale_blocks(ctx),
        P(f"Und dann geht es los: Der Hackathon ist {HACKATHON_TEXT}. Die genaue "
          "Uhrzeit bekommst du über den Newsletter. Wir freuen uns riesig auf dich!"),
    ])


def w9_finale_not_registered(ctx: MailContext) -> dict:
    return compose(ctx, "Übermorgen ist Finale", [
        *finale_blocks(ctx),
        P(f"Am selben Tag startet der HackTheRied-Hackathon {HACKATHON_TEXT}. "
          "Die Uhrzeit folgt über den Newsletter. Du bist herzlich eingeladen – "
          "Vorkenntnisse brauchst du keine."),
        Button("Zum Hackathon anmelden", ctx.hackathon_url),
    ])


# --- w10-thanks -------------------------------------------------------------

def thanks_blocks(ctx: MailContext) -> list:
    return [
        P(f"Die HackTheRied Quest ist zu Ende. {people(ctx.participants_all)} haben "
          f"mitgemacht und zusammen {ctx.total_solves_all} Mal eine Quest gelöst. "
          "Danke, dass du dabei warst!"),
    ]


def next_steps() -> list:
    return [
        P("Wie es weitergeht? HackTheRied ist ein offenes Projekt, bei dem du "
          "jederzeit mitmachen kannst – mit Ideen, Daten oder Code. Neuigkeiten "
          "bekommst du über unseren Newsletter, und auf der Website findest du alles "
          "rund ums Projekt."),
    ]


def w10_thanks_active(ctx: MailContext) -> dict:
    return compose(ctx, "Danke!", [
        *thanks_blocks(ctx),
        P(f"Du selbst hast {quests(ctx.solved_count)} gelöst. Darauf kannst du "
          "stolz sein! Die Quests bleiben noch eine Weile online, falls du nachschauen "
          "oder anderen zeigen möchtest, was du geschafft hast."),
        *next_steps(),
        Button("Zur HackTheRied-Website", ctx.site_url),
    ])


def w10_thanks_none(ctx: MailContext) -> dict:
    return compose(ctx, "Danke!", [
        *thanks_blocks(ctx),
        P("Vielleicht hat dir diesmal die Zeit gefehlt – kein Problem. Die Quests "
          "bleiben noch eine Weile online, du kannst also gern noch hineinschauen."),
        *next_steps(),
        Button("Zur HackTheRied-Website", ctx.site_url),
    ])


# --- triggered --------------------------------------------------------------

def help_mail(ctx: MailContext) -> dict:
    quest = ctx.help_quest or QuestRef(1, "Quest", ctx.quest_url)
    return compose(ctx, f"Kleiner Tipp zu Quest {quest.number}", [
        P(f"Quest {quest.number} „{quest.title}“ hat es in sich – da probiert man "
          "schon mal öfter. Hier ein paar Ideen, die oft weiterhelfen:"),
        Bullets((
            "Schau dir den Tipp an: Bei jeder Quest gibt es einen Tipp-Knopf.",
            ("Zeitzone: Viele Daten sind in UTC angegeben, nicht in deutscher Zeit "
             "(im Winter eine Stunde Unterschied)."),
            "Komma oder Punkt: Achte darauf, welches Format verlangt ist.",
            "Einheit weglassen: Meist ist nur die Zahl gefragt, ohne „°C“ oder „km“.",
            "Zeitraum: Nimm genau den Zeitraum, der in der Aufgabe steht.",
        )),
        P(f"Wenn du trotzdem feststeckst, schreib uns an {CONTACT}. Wir helfen gern!"),
        Button(f"Zu Quest {quest.number}", quest.url),
    ])


def comeback(ctx: MailContext) -> dict:
    subject = ("Wir vermissen dich bei der Quest" if ctx.comeback_round == 1
               else "Die Quest wartet noch auf dich")
    waiting = len(ctx.unsolved_open_numbers)
    return compose(ctx, subject, [
        P("Wir vermissen dich bei der HackTheRied Quest! Inzwischen sind "
          f"{quests(ctx.open_count)} freigeschaltet, {waiting} davon warten noch auf dich."),
        P("Keine Sorge: Alles bleibt offen, du kannst jederzeit weitermachen – in "
          "deinem Tempo. Der Tipp-Knopf hilft, wenn du hängst, und KI ist erlaubt."),
        next_button(ctx),
        P(release_sentence(ctx) + " Denk an deine Bausteine: Schreib sie dir auf, du "
          "brauchst sie für das Finale. Wir freuen uns, wenn du wieder vorbeischaust!"),
    ])


TEMPLATES = {
    ("welcome", "welcome"): welcome,
    ("w1-share", "share"): w1_share,
    ("w2-firstweek", "all"): w2_firstweek_all,
    ("w2-firstweek", "some"): w2_firstweek_some,
    ("w2-firstweek", "none"): w2_firstweek_none,
    ("w3-website", "ontrack"): w3_website_ontrack,
    ("w3-website", "behind"): w3_website_behind,
    ("w3-website", "none"): w3_website_none,
    ("w4-halftime", "ontrack"): w4_halftime_ontrack,
    ("w4-halftime", "behind"): w4_halftime_behind,
    ("w4-halftime", "none"): w4_halftime_none,
    ("w5-backstage", "ontrack"): w5_backstage_ontrack,
    ("w5-backstage", "behind"): w5_backstage_behind,
    ("w5-backstage", "none"): w5_backstage_none,
    ("w6-hackathon", "registered"): w6_hackathon_registered,
    ("w6-hackathon", "not_registered"): w6_hackathon_not_registered,
    ("w7-team", "team_has"): w7_team_has,
    ("w7-team", "team_looking"): w7_team_looking,
    ("w7-team", "team_solo"): w7_team_solo,
    ("w7-team", "team_unknown"): w7_team_unknown,
    ("w7-team", "not_registered"): w7_team_not_registered,
    ("w8-endspurt", "registered"): w8_endspurt_registered,
    ("w8-endspurt", "not_registered"): w8_endspurt_not_registered,
    ("w9-finale", "registered"): w9_finale_registered,
    ("w9-finale", "not_registered"): w9_finale_not_registered,
    ("w10-thanks", "active"): w10_thanks_active,
    ("w10-thanks", "none"): w10_thanks_none,
    ("help", "help"): help_mail,
    ("comeback", "comeback"): comeback,
}


def template_family(mail_key: str) -> str:
    """'help-q7' → 'help', 'comeback-2' → 'comeback', campaign keys unchanged."""
    if mail_key.startswith("help-q"):
        return "help"
    if mail_key.startswith("comeback-"):
        return "comeback"
    return mail_key


def segments_for(mail_key: str) -> list[str]:
    family = template_family(mail_key)
    return [segment for key, segment in TEMPLATES if key == family]


def render(mail_key: str, segment: str, ctx: MailContext) -> dict:
    template = TEMPLATES.get((template_family(mail_key), segment))
    if template is None:
        raise KeyError(f"Keine Vorlage für {mail_key}/{segment}")
    return template(ctx)
