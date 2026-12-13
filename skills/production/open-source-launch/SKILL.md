---
name: open-source-launch
version: 0.1.0
type: skill
author: Ocean Contributors
created: 2026-12-13
updated: 2026-12-13
description: "Verwenden, wenn ein Open-Source-Projekt oder Release bekannt gemacht werden soll (z. B. 'Launch planen', 'Show HN vorbereiten', 'in awesome-Listen eintragen', 'MCP-Server registrieren', /open-source-launch). Liefert Startplan, README-Kopf, Release Notes und eine Einreichungstabelle; der Mensch gibt jede Einreichung frei. NICHT verwenden für Reddit-Antworten (community-outreach) oder Spam."
category: production
tags: [launch, open-source, readme, release-notes, show-hn, product-hunt, awesome-liste, mcp-registry, marketing]
language: de
standalone: true
anthropic_compatible: true
bach_compatible: false
bach_origin: false
status: active
visibility: public
dependencies:
  tools: []
  services: []
  protocols: [product-marketing-context, marketing-umbrella, community-outreach, llm-text-hygiene]
  python: []
provenance:
  origin: "custom"
  origin_path: "skills/production/open-source-launch/"
  origin_version: "0.1.0"
---

# Open-Source-Launch

## Zweck

Ein Repo wird nicht dadurch gefunden, dass es öffentlich ist. Dieser Skill macht aus einem fertigen Stand einen **Startplan mit Einreichungstabelle**: was zuerst im Repo stimmen muss, welche Texte entstehen, wohin eingereicht wird, in welcher Reihenfolge. **Mensch entscheidet jede Einreichung** und schickt sie selbst ab; der Skill entwirft, prüft und trackt. Nichts wird automatisch gepostet.

Zuerst `product-marketing-context` lesen. Bereitschaft prüfen: läuft die Installation auf einem frischen System, passt die Doku zum Verhalten, ist die Lizenz gesetzt? Sonst zuerst das, nicht der Launch.

## Phase 0: Repo launch-fähig machen

- **README-Kopf** (erste Bildschirmseite): Name; ein Satz Nutzen; Installationsbefehl, der getestet wurde; ein Beispiel mit echter Ausgabe; Status (Alpha/Beta/stabil) ehrlich; Lizenz; Link zu Doku. Keine Badge-Wand, keine Superlative.
- **GitHub-Community-Profil**: README, LICENSE, CONTRIBUTING, Verhaltenskodex, Issue-Vorlagen vorhanden (Seite „About community profiles for public repositories“ in der GitHub-Dokumentation).
- **Topics und Beschreibung** am Repo setzen (Suchbegriffe, die Nutzer wirklich tippen).
- **Release mit Release Notes**: Version, Was ist neu, Bekannte Grenzen, Upgrade-Hinweis, Dank. Nur Behauptungen, die der Code trägt.
- **KI-Herkunftsvermerk** (einstellbar, siehe unten) in README-Fuß oder Beitragstext, falls KI beteiligt war.

## Phase 1: Texte (jeder Text einzeln, jeweils für den Zielort geschrieben)

| Text | Länge und Ton |
|---|---|
| README-Kopf | kurz, nüchtern |
| Release Notes | Liste, nachprüfbar |
| Show-HN-Titel und Erstkommentar | Titel beginnt mit „Show HN“; Erstkommentar erzählt persönlich, wie und warum das gebaut wurde |
| Product-Hunt-Eintrag | Tagline, Beschreibung, Medien; **Regeln der Plattform vor der Einreichung selbst lesen** (hier nicht belegt) |
| Listen-Eintrag (awesome) | eine Zeile nach dem Muster der Liste |
| Registry-Eintrag | Metadaten-Datei laut Registry |

Alle Texte: Umgangssprache statt Werbesprache, kein Satzbau-Muster, das nach Maschine klingt (`llm-text-hygiene`).

## Phase 2: Einreichen (Plattformen und belegte Regeln)

Stand der Quellen 2026-12-13.

- **Hacker News / Show HN.** Show HN ist für etwas, das andere ausprobieren können; „Show HN“ am Titelanfang; keine Landingpages; Neuerungen wie „Foo 1.3.1 ist raus“ sind in der Regel kein Show HN, eine große Überarbeitung kann es sein; **nicht Freunde um Upvotes bitten**. Die Richtlinien verbieten **generierten oder KI-bearbeiteten Text in Beiträgen und Kommentaren** und das Automatisieren von Beiträgen: Show-HN-Text und Antworten schreibt der Mensch selbst; der Skill liefert nur Stichpunkte und Faktenprüfung. Quellen: `news.ycombinator.com/showhn.html`, `news.ycombinator.com/newsguidelines.html`.
- **awesome-Listen.** Jede Liste hat eigene Regeln; für die Hauptliste `sindresorhus/awesome` gilt laut Vorlage u. a.: vollständig KI-erzeugte Pull Requests werden nicht akzeptiert, kein Entwurfs-PR, passende Lizenz der Liste (CC0 empfohlen). Vor jedem Eintrag die Beitragsregeln der Liste lesen und den Pull Request selbst stellen.
- **MCP-Register.** Für MCP-Server: offizielles MCP-Register (Vorschau-Status laut Dokumentation), Veröffentlichen mit `mcp-publisher` und einer `server.json`, Namensraum z. B. `io.github.<konto>/<name>`, Paketveröffentlichung (npm usw.) vorher; die Registry hostet nur Metadaten. Quelle: `modelcontextprotocol.io/registry/quickstart`. Der Status kann sich ändern: Seite vor dem Einreichen lesen.
- **Product Hunt, AlternativeTo, Verzeichnisse.** Nachschlagewerke `launch` und `directory-submissions` (`coreyhaines31/marketingskills`, MIT) enthalten Abläufe und Listen; die Regeln der Plattformen sind **hier nicht belegt**. Vor der Einreichung offizielle Hinweise lesen, Zeitplan und Konten beim Menschen lassen.
- **Reddit und Foren.** Nicht per Skill posten. Übergang: `community-outreach` (Mensch-in-der-Schleife, Quellcode-Faktenprüfung, Sperrliste). Selbstwerbung in Subreddits nur nach Lesen der Subreddit-Regeln; Unauthentifizierter JSON-Zugriff auf Reddit lieferte 2026-12-13 HTTP 403, Recherche dort nur über die offizielle API oder Websuche.
- **Eigene Kanäle** (Blog, Newsletter, Social-Konten): Werbung als Werbung erkennbar halten, E-Mail-Werbung nur mit Einwilligung (`marketing-umbrella`).

## Einreichungstabelle (ausgeben und pflegen)

| Ziel | Text fertig | Regeln gelesen (Datum) | Mensch hat freigegeben | Abgeschickt (Datum, Link) | Ergebnis |
|---|---|---|---|---|---|

Reihenfolge: Repo und Release zuerst; ein bis zwei Einreichungen pro Tag, damit Fragen beantwortet werden können; **am Tag der Einreichung erreichbar sein**.

## KI-Herkunftsvermerk (Platzhalter, einstellbar)

Wo Beiträge oder Bilder KI-Anteile haben, kurzer Vermerk in der Form:

`<VERMERK>` = `Idee & Abnahme: <Name> · Textassistenz: LLM-gestützt · Bild: KI-generiert`

`<Name>` und die Bausteine setzt der Mensch je Projekt in `MARKETING-KONTEXT.md` (Abschnitt „Ton und Wörter“). „Abnahme“ bleibt als Beleg der menschlichen redaktionellen Verantwortung im Vermerk. Zum rechtlichen Hintergrund (Art. 50 KI-Verordnung) siehe `marketing-umbrella`. **Ausnahme Hacker News:** dort ist generierter Text ohnehin unerwünscht (siehe oben).

## Nach dem Launch

Antworten auf Fragen und Issues innerhalb eines Tages; Fehlerberichte sofort ins Issue-System; Dank im Changelog; nach einer Woche Lernpunkte in `MARKETING-KONTEXT.md` (welche Kanäle brachten Besucher, was war missverständlich). Zahlen nur aus Messung (Repo-Traffic, Download-Statistik), nie schätzen.

## Selbstaktualisierung

Plattformregeln ändern sich: vor jeder Einreichung Quelle neu lesen, Datum in der Tabelle eintragen. Abweichungen gegen diesen Skill hier nachtragen.

## Changelog

### 0.1.0 (2026-12-13)
- Erstfassung. Plattformregeln aus Hacker-News-Richtlinien, `sindresorhus/awesome` (Pull-Request-Vorlage) und MCP-Register-Dokumentation (Stand 2026-12-13); Ablaufgerüst aus der Analyse von `launch` und `directory-submissions` (`coreyhaines31/marketingskills`, MIT, Kopf `64d38bd2457a`), Text eigenständig.
