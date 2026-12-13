---
name: recent-voices-research
version: 0.1.0
type: skill
author: Ocean Contributors
created: 2026-12-13
updated: 2026-12-13
description: "Verwenden, wenn man wissen will, was Nutzer in den letzten Wochen zu einem Thema, Produkt oder Werkzeug sagen (z. B. 'was sagen Leute gerade über X', 'Nutzerstimmen der letzten 30 Tage', 'Stimmung zu Y', /recent-voices-research). Sammelt belegte Stimmen aus freien, offiziellen Schnittstellen und gewichtet nach Reaktionen. NICHT verwenden für Literaturrecherche (deep-research) oder Antworten in Threads (community-outreach)."
category: web
tags: [recherche, nutzerstimmen, hacker-news, stack-exchange, github, mastodon, marktforschung, web]
language: de
standalone: true
anthropic_compatible: true
bach_compatible: false
bach_origin: false
status: active
visibility: public
dependencies:
  tools: [curl]
  services: []
  protocols: [product-marketing-context, deep-research, community-outreach, video-transcriber]
  python: []
provenance:
  origin: "custom"
  origin_path: "skills/web/recent-voices-research/"
  origin_version: "0.1.0"
---

# Aktuelle Nutzerstimmen

## Zweck

Herstellerseiten und Rankings erzählen, was Anbieter sagen. Dieser Skill sammelt, **was Menschen in den letzten Wochen tatsächlich schreiben**: Beschwerden, Wünsche, Vergleiche, Missverständnisse. Ergebnis ist ein kurzer, belegter Bericht, mit dem Texte (`store-listing-optimization`, `open-source-launch`, `seo-audit`) auf echte Wörter und echte Sorgen zielen.

Abgrenzung: `deep-research` = breite, quellenübergreifende Recherche über Fachwissen; **dieser Skill** = zeitlich begrenzte Stimmen der Nutzer; `community-outreach` = in Threads antworten (dort ist der Mensch in der Schleife; dieser Skill schreibt nirgends hin und liest nur).

## Entscheidung: last30days geprüft, nicht übernommen

Zuerst geprüft wurde `mvanhorn/last30days-skill` (MIT, Kopf `2f6d2437a734`), der genau dies leistet. Messung am 2026-12-13 in einer isolierten Umgebung (leeres Home, keine Schlüssel, nur `--preflight`, es wird nicht recherchiert):

- **Ohne Schlüssel lauffähig:** der Preflight meldete „Ready to research with safe defaults“ mit den Quellen Reddit, Hacker News, Polymarket, GitHub; laut README brauchen X, TikTok/Instagram/LinkedIn eigene Schlüssel oder Cookies, TikTok und Instagram laufen über einen Scraping-Dienst (ScrapeCreators, Bezahlstufe nach 10.000 freien Aufrufen).
- **Nicht übernommen, weil:** das Paket rund 47 MB groß ist, ein `Stop`-Hook nach jedem Turn Berichte auf der Platte ablegt, Browser-Cookies und Scraping-Dienste zu den Optionen gehören und ein Reddit-Zugang mit dem eigenen Konto vorgesehen ist. Das ist mehr Eingriff, als eine Bibliothek ohne Prüfung jedem Nutzer zumuten sollte.
- **Wer ihn dennoch will:** selbst installieren (`npx skills add mvanhorn/last30days-skill -g`), Preflight lesen, Optionen bewusst wählen. Dieser Skill ist die schlanke Alternative über freie, offizielle Wege.

## Freie Quellen (gemessen 2026-12-13, ohne Schlüssel)

Alle Beispiele mit `curl`; `T` = Unix-Zeit von heute minus 30 Tage (`python -c "import time;print(int(time.time())-30*86400)"`).

| Quelle | Aufruf | Messung | Hinweise |
|---|---|---|---|
| Hacker News (Algolia-API) | `https://hn.algolia.com/api/v1/search_by_date?query=<begriff>&tags=story&numericFilters=created_at_i>$T&hitsPerPage=20` | HTTP 200, Treffer mit Punkten und Kommentarzahl | Kommentare einer Story: `…/api/v1/items/<id>`; Gewichtung nach `points`, `num_comments` |
| Stack Exchange | `https://api.stackexchange.com/2.3/search/advanced?q=<begriff>&site=stackoverflow&sort=votes&order=desc&fromdate=$T&pagesize=20` (mit `--compressed`) | HTTP 200, Felder `score`, `view_count`, `answer_count` | Inhalte stehen unter CC BY-SA 4.0 (`content_license`): bei Zitaten Quelle nennen |
| GitHub-Suche | `https://api.github.com/search/issues?q=<begriff>+created:>JJJJ-MM-TT&sort=reactions&per_page=20` | HTTP 200 ohne Anmeldung | Reaktionen als Gewicht; Ratenbegrenzung der API-Dokumentation entnehmen, wenn Fehler 403/429 kommen |
| Mastodon (öffentliche Hashtag-Zeitleiste) | `https://<instanz>/api/v1/timelines/tag/<hashtag>?limit=20` | HTTP 200 auf einer großen Instanz | nur Hashtags, keine Volltextsuche; Instanzregeln beachten |
| Websuche mit Zeitfilter | Suchwerkzeug des Agenten, „letzter Monat“ | je nach Werkzeug | für Foren, Blogs, Rezensionsseiten; Datum der Treffer prüfen |
| YouTube | Titel und Kommentare nur über die Seite; Transkripte mit dem Skill `video-transcriber` | – | nur für einzelne, bewusst gewählte Videos |
| Reddit | **unauthentifizierter JSON-Zugriff lieferte HTTP 403** | gemessen | nur über die offizielle API (Registrierung nötig) oder die Websuche; keine Umgehung |

**Bewusst weggelassen:** Plattformen ohne freie, offizielle Leseschnittstelle (X, TikTok, Instagram, LinkedIn). Das Auslesen über Scraping-Dienste oder Browser-Cookies ist nicht Teil dieses Skills; wer dort recherchieren will, nutzt die jeweilige offizielle Funktion oder entscheidet selbst und dokumentiert es.

## Ablauf

1. **Frage schärfen:** Thema, Zeitraum (Standard 30 Tage), Sprache(n), gewünschter Nutzen des Berichts. Suchbegriffe doppelt prüfen: Produktname, Gattungsbegriff, typische Klage („… geht nicht“, „… Alternative“).
2. **Sammeln:** je Quelle höchstens 20–30 Treffer, nur im Zeitraum. Je Treffer festhalten: Quelle, Datum, Link, Kernaussage (eigene Kurzfassung oder kurzes Zitat), Gewicht (Punkte, Stimmen, Reaktionen).
3. **Gewichten, nicht zählen:** Was viele Stimmen hat, zählt mehr; aber nach Quelle getrennt auswerten (Hacker News ist nicht „die Nutzer“). **Kein Ranking über Quellen hinweg** mit erfundener Skala.
4. **Muster bilden:** wiederkehrende Beschwerden, genannte Alternativen, Wörter, die Menschen benutzen, Missverständnisse, Wünsche. Jedes Muster mit mindestens zwei unabhängigen Belegen; sonst „Einzelstimme“.
5. **Bericht (kurz):**

```markdown
# Nutzerstimmen: <Thema> · <Zeitraum> · Stand <Datum>
## Kernaussagen (3–5, je mit Belegzahl)
## Wörter der Nutzer (für Texte)
## Beschwerden / Wünsche / Alternativen
## Belege (Quelle · Datum · Link · Gewicht)
## Lücken und Verzerrung (welche Quellen fehlten, welche Gruppe überrepräsentiert ist)
```

## Regeln

- **Nur lesen, nie schreiben.** Kein Posten, kein Konto anlegen, keine Umgehung von Sperren.
- **Personenbezug sparsam:** Nutzernamen und Profile im Bericht weglassen, wo sie für die Aussage nicht nötig sind; keine Personenprofile bilden.
- **Zitate kurz und mit Link**; Lizenzen beachten (Stack Exchange: CC BY-SA 4.0).
- **Verzerrung ausweisen:** Wer schreibt in Foren, ist nicht „der Markt“. Der Bericht sagt, was er nicht abdeckt.
- **Keine Zahlen erfinden**; leere Quellen als „nichts gefunden“ melden.

## Selbstaktualisierung

Schnittstellen ändern sich: Aufrufe vor Gebrauch einmal testen (Statuscode, Feld vorhanden) und im Bericht das Datum nennen. Neue freie Quellen mit Messung hier nachtragen.

## Changelog

### 0.1.0 (2026-12-13)
- Erstfassung. Entscheidung gegen die Übernahme von `last30days-skill` mit Messung; freie Quellen am 2026-12-13 gemessen (Hacker News, Stack Exchange, GitHub, Mastodon: HTTP 200; Reddit unauthentifiziert: HTTP 403).
