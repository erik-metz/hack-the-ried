# Station 2: Frontend – die Website

Alles, was du im Browser auf **hack-the-ried.de** siehst, ist das **Frontend**. Der
Code liegt im Ordner [`www/hack-the-ried/`](https://github.com/erik-metz/hack-the-ried/tree/entdecker-2026/www/hack-the-ried).

## Die Bausteine

- **Next.js**: ein Framework für Websites, das auf **React** aufbaut. React zerlegt
  eine Seite in wiederverwendbare **Komponenten** (zum Beispiel „Karte“, „Kopfzeile“,
  „Terminliste“).
- **TypeScript**: JavaScript mit Typen. Dateien enden auf `.ts` oder `.tsx`.
- **Tailwind CSS**: Gestaltung über kurze Klassennamen direkt im Code.
- **Leaflet**: die Bibliothek für die interaktive Karte.
- **Vercel**: der Dienst, der die Website im Internet ausliefert. Bei jeder Änderung
  auf GitHub baut Vercel die Seite automatisch neu.

## Seiten sind Ordner

Next.js nutzt den **App Router**: Jeder Ordner unter
[`www/hack-the-ried/app/`](https://github.com/erik-metz/hack-the-ried/tree/entdecker-2026/www/hack-the-ried/app)
wird zu einer Adresse. Der Ordner `app/termine/` wird zu `hack-the-ried.de/termine`,
`app/karte/` zu `/karte`. In jedem dieser Ordner liegt eine `page.tsx`. Schau dir ein
paar Ordnernamen an. Welche Seiten kennst du schon aus den ersten Quests?

## Die Zutatenliste: `package.json`

Jedes JavaScript-Projekt hat eine Datei `package.json`. Sie ist so etwas wie die
**Zutatenliste**: Unter `dependencies` stehen alle Bibliotheken, die das Projekt
braucht, jeweils mit **Versionsnummer**. Versionsnummern haben meist drei Teile,
`HAUPT.NEBEN.PATCH`, zum Beispiel `4.2.1`. Steht ein `^` davor, darf auch eine
neuere kompatible Version installiert werden. Steht keins davor, ist die Version
genau festgelegt („gepinnt“).

## Deine Spur

Öffne die Zutatenliste der Website beim Tag `entdecker-2026`:

<https://github.com/erik-metz/hack-the-ried/blob/entdecker-2026/www/hack-the-ried/package.json>

Suche unter `dependencies` den Eintrag für **`next`**. Welche Version ist dort
festgelegt? Achte darauf, die Nummer genau so abzuschreiben, wie sie dasteht.

[← Station 1](01-ueberblick.md) · [Weiter zu Station 3: Server →](03-server.md)
