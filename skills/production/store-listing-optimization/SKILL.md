---
name: store-listing-optimization
version: 0.1.1
type: skill
author: Ocean Contributors
created: 2026-12-13
updated: 2026-12-13
description: "Verwenden, wenn ein App-Store-Eintrag geschrieben oder verbessert werden soll (z. B. 'Store-Beschreibung schreiben', 'Suchbegriffe für den Microsoft Store', 'warum wird meine App nicht gefunden', /store-listing-optimization). Prüft Titel, Kurzbeschreibung, Suchbegriffe, Bilder und Trailer gegen belegte Feldgrenzen. NICHT verwenden für die Einreichung selbst oder Webseiten-SEO (seo-audit)."
category: production
tags: [store, microsoft-store, aso, listing, suchbegriffe, screenshots, marketing]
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
  protocols: [product-marketing-context, marketing-umbrella]
  python: []
provenance:
  origin: "custom"
  origin_path: "skills/production/store-listing-optimization/"
  origin_version: "0.1.0"
---

# Store-Eintrag optimieren (Microsoft Store zuerst)

## Zweck

Ein Store-Eintrag hat feste Felder mit festen Grenzen. Dieser Skill füllt sie so, dass Menschen den Nutzen in wenigen Sekunden verstehen und die Store-Suche das Produkt zuordnen kann, und hält die Grenzen mit Quelle fest. **Er endet mit einer Einreichungstabelle** (Feld, Text, Zeichenzahl, Status). Die Einreichung selbst macht der Mensch.

Zuerst `product-marketing-context` lesen (`MARKETING-KONTEXT.md`); fehlt die Datei, zuerst dort anlegen.

## Feldgrenzen Microsoft Store (Partner Center, Stand der Quelle 2026-10-14)

| Feld | Grenze laut Microsoft Learn |
|---|---|
| Beschreibung | Pflicht, bis 10.000 Zeichen, reiner Text |
| Kurzbeschreibung | optional, Feld bis 1.000 Zeichen; in manchen Ansichten nur die ersten 270 sichtbar → Kernaussage in 270 Zeichen; ohne Eintrag wird der erste Absatz der Beschreibung verwendet, **bis 500 Zeichen** laut [MSIX-Seite](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/add-and-edit-store-listing-info) (ebenso PWA), **die ersten 100 Zeichen** laut [MSI/EXE-Seite](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msi/add-and-edit-store-listing-info) → Widerspruch bei Microsoft Learn, Kurzbeschreibung deshalb immer selbst füllen |
| Funktionsliste (Features) | bis 20 Einträge, je höchstens 200 Zeichen, wenige Wörter, keine eigenen Aufzählungszeichen |
| Suchbegriffe | bis 7 Begriffe, höchstens 21 Wörter insgesamt; je Begriff **30 Zeichen** laut [FAQ „Submit your app“](https://github.com/MicrosoftDocs/windows-dev-docs/blob/a3812316d9d6/hub/apps/publish/faq/submit-your-app.md) und [Store-Submission-API](https://learn.microsoft.com/en-us/windows/apps/publish/store-submission-api), **40 Zeichen** laut [„Add additional information“](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/add-additional-information) (MSIX, ebenso PWA) → Widerspruch bei Microsoft Learn; im Zweifel 30 einhalten, **im Formular zählt, was es annimmt** |
| Screenshots | mindestens 1 Pflicht; bis 10 Desktop, bis 8 je andere Geräteklasse; PNG, höchstens 50 MB; Desktop ab 1366 × 768 (4K bis 3840 × 2160); empfohlen: mindestens 4 je Gerätefamilie, die FAQ empfiehlt 5–8 |
| Store-Logo / App-Kachel-Icon | Logo Pflicht; 1:1-Kachel 300 × 300 empfohlen (wird dem Paket-Icon vorgezogen) |
| Trailer | optional, bis 15; MP4 oder MOV, 1920 × 1080; Vorschaubild PNG 1920 × 1080; Untertitel als WebVTT (< 50 MB), Audiobeschreibung als MP3 (< 500 MB) |
| Datenschutz-URL | in der FAQ als Pflichtfeld genannt, besonders bei personenbezogenen Daten |
| Preis / Testphase | frei oder Preisstufe; Testphase zeitlich begrenzt (1, 7, 15 oder 30 Tage) oder unbegrenzt → `pricing-and-packaging` |
| Produktseiten-Experimente | A/B-Test von Symbolen und Screenshots; laufen höchstens 90 Tage, durchlaufen die Zertifizierung |

Quellen (alle im Quelltext von Microsoft Learn, `MicrosoftDocs/windows-dev-docs`, Stand `a3812316d9d6`, 2026-10-14):
`windows/apps/publish/publish-your-app/msix/add-and-edit-store-listing-info`, `…/screenshots-and-images`, `…/price-and-availability`, `windows/apps/publish/faq/submit-your-app`, `windows/apps/publish/publish-your-app/product-page-experiments`, `…/faqs/responsible-ai-faq-ai-generated-keywords`.

**Vor jeder Zahl im fertigen Text:** Feld im Partner Center ansehen. Microsoft ändert Grenzen; diese Tabelle ist Stand der Quelle, nicht Garantie.

## Ablauf

1. **Kontext lesen** und Hauptsuchabsicht festlegen: Welches Wort tippt jemand, der das Produkt braucht? Nur Wörter, die er wirklich nutzt (aus Support-Mails, Foren, `recent-voices-research`), keine Produktjargon-Wörter.
2. **Titel**: Produktname plus, falls Platz und Reservierung es erlauben, ein kurzer Zusatz, der die Aufgabe nennt. Name vorher als reserviert prüfen (Partner Center, „App-Namen reservieren“).
3. **Kurzbeschreibung (≤ 270 Zeichen)**: Wer, was, wodurch besser als die Alternative. Erster Satz trägt den Nutzen; kein Wiederholen der Beschreibung.
4. **Beschreibung**: Absatz 1 Nutzen und Zielgruppe; dann je Absatz eine Aufgabe, die der Nutzer erledigen kann; Grenzen ehrlich nennen; Suchwörter natürlich einbauen (die FAQ rät zu natürlichem Einsatz, nicht zu Wortlisten).
5. **Features**: Verbphrase plus Ergebnis, höchstens 200 Zeichen, nur Funktionen, die es im aktuellen Release gibt.
6. **Suchbegriffe (≤ 7)**: Kernfunktionen und Anwendungsfälle; keine fremden Markennamen, keine Allgemeinwörter wie „kostenlos“ oder „beste“, nichts Irreführendes (laut FAQ ein Richtlinienverstoß). Der Microsoft-Vorschlagsdienst für KI-Schlagwörter nutzt Name und Beschreibung als Eingabe und fügt nichts automatisch hinzu; Vorschläge wie jede KI-Ausgabe prüfen.
7. **Bilder**: erster Screenshot zeigt das Ergebnis, nicht das Menü; je Screenshot ein Satz Beschriftung im Bild nur, wenn lesbar in Kachelgröße; keine Flaggen, Währungen und sensiblen Symbole (Learn-Hinweis zu Werbebildern).
8. **Lokalisierung**: mindestens die Sprachen, die das Produkt wirklich unterstützt; ungeprüfte Maschinenübersetzung nicht einreichen.
9. **Einreichungstabelle** ausgeben:

| Feld | Text | Zeichen | Grenze | Quelle der Aussage | Status |
|---|---|---|---|---|---|

## Übergang zur Einreichung

Dieser Skill liefert Texte und Tabelle. **Nicht** Teil davon: Formulare im Partner Center ausfüllen, Pakete hochladen, Altersfreigabe, Preise setzen, Testlauf mit dem Nutzer. Dafür den in dem Projekt vorhandenen Einreichungs- und Testablauf verwenden; fehlt er, die Einreichungstabelle als Übergabedokument an den Menschen geben und auf `pricing-and-packaging` und `marketing-umbrella` (Rechtswarnungen) verweisen. **Der Mensch gibt jede Einreichung frei.**

## Andere Stores

Apple App Store und Google Play haben andere Felder und Grenzen. Das Nachschlagewerk `aso` aus `coreyhaines31/marketingskills` (MIT) enthält Bewertungsraster; die Grenzen darin sind **hier nicht gegen die offiziellen Seiten geprüft** und vor Nutzung zu verifizieren. Dieser Skill macht dazu keine Zahlenaussagen.

## Qualitätsprüfung vor Abgabe

- Jede Funktionsbehauptung im Code oder Release belegbar?
- Kein „Bestseller“, „Nr. 1“, „kostenlos“ ohne Beleg und ohne Einschränkung (Preisangaben: `marketing-umbrella`).
- KI-erzeugte Bilder oder Texte: Kennzeichnung nach `marketing-umbrella`.
- Datenschutz-URL und Support-Kontakt erreichbar.

## Selbstaktualisierung

Neue Feldgrenzen zuerst gegen die Microsoft-Learn-Seite prüfen und mit Datum in der Tabelle eintragen. Abweichende Beobachtungen aus dem Partner Center haben Vorrang vor dieser Tabelle.

## Changelog

### 0.1.1 (2026-12-13)
- Beide Widersprüche bei Microsoft Learn benannt, mit Links (Ersatz der Kurzbeschreibung 500 gegen 100 Zeichen; Suchbegriffe 30 gegen 40 Zeichen). Gegenprüfung am 2026-12-13 gegen den Quelltext (`a3812316d9d6`) und die Learn-Seiten; die FAQ-Seite ist nur im Quelltext prüfbar, ihre Learn-Adresse leitet derzeit auf die Übersicht um.

### 0.1.0 (2026-12-13)
- Erstfassung. Feldgrenzen aus Microsoft Learn (Stand 2026-10-14); Vorlage für die Aufgabenstruktur aus der Analyse von `aso` und `directory-submissions` (`coreyhaines31/marketingskills`, MIT, Kopf `64d38bd2457a`), Text eigenständig.
