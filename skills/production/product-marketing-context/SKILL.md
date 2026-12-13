---
name: product-marketing-context
version: 0.1.0
type: skill
author: Ocean Contributors
created: 2026-12-13
updated: 2026-12-13
description: "Verwenden, bevor Marketing-Texte, Store-Einträge, Launch-Pläne oder SEO-Arbeit entstehen (z. B. 'wer ist die Zielgruppe', 'Positionierung festlegen', 'Produktkontext für Marketing', /product-marketing-context). Legt einmal pro Produkt eine knappe Kontextdatei an, die alle Marketing-Skills lesen. NICHT verwenden für fertige Texte (textproduction) oder Entscheidungen (decide)."
category: production
tags: [marketing, positionierung, zielgruppe, kontext, produktbeschreibung]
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
  protocols: [marketing-umbrella]
  python: []
provenance:
  origin: "custom"
  origin_path: "skills/production/product-marketing-context/"
  origin_version: "0.1.0"
---

# Produkt-Marketing-Kontext

## Zweck

Marketing-Skills fragen sonst bei jedem Aufruf dasselbe ab (Wer nutzt das? Wogegen tritt es an? Welcher Ton?). Dieser Skill erzeugt **eine** kurze Kontextdatei je Produkt, die danach `store-listing-optimization`, `open-source-launch`, `pricing-and-packaging`, `seo-audit` und `recent-voices-research` zuerst lesen. Die Idee stammt aus dem Skill `product-marketing-context` im Repo `coreyhaines31/marketingskills` (MIT); Aufbau, Fragen und Text sind hier eigenständig und auf diese Bibliothek zugeschnitten.

## Ablauf

1. **Vorhandene Datei suchen.** Zuerst im Projekt nach `MARKETING-KONTEXT.md` (Standardname, im Projektwurzelverzeichnis) suchen. Existiert sie, lesen, auf Veraltetes prüfen, nur Abweichungen nachfragen.
2. **Aus dem Bestand vorbefüllen, nicht abfragen.** README, Store-Eintrag, Webseite, Changelog und Issues lesen und daraus einen Entwurf bauen. Nur echte Lücken als Fragen stellen (höchstens fünf auf einmal, jeweils mit eigenem Vorschlag).
3. **Datei schreiben** (Vorlage unten), jede Aussage mit Herkunft (`Quelle: README`, `Quelle: Nutzer`, `Quelle: Annahme`).
4. **Annahmen kennzeichnen.** Was nicht belegt ist, steht unter „Annahmen, zu prüfen“. Zahlen (Nutzer, Downloads, Umsatz) nie schätzen.

## Vorlage `MARKETING-KONTEXT.md`

```markdown
# Marketing-Kontext: <Produktname>
Stand: <Datum> · Gepflegt von: <Person> · Nächste Prüfung: <Datum>

## Produkt in einem Satz
<Was es tut, für wen, wodurch es sich unterscheidet. Ein Satz, ohne Fachwort-Nebel.>

## Zielgruppen (höchstens drei)
| Gruppe | Aufgabe, die sie erledigen wollen | Schmerz heute | Wo sie suchen |
|---|---|---|---|

## Alternativen heute
<Was nutzen sie stattdessen, auch „Excel“ oder „gar nichts“. Je Alternative: Stärke, Schwäche.>

## Beleg-Basis
<Nur Prüfbares: Funktionen aus dem Code, Messwerte, Nutzerzitate mit Quelle. Keine Superlative ohne Beleg.>

## Ton und Wörter
<Anrede (du/Sie), erlaubte und verbotene Wörter, Sprache(n).>

## Grenzen (was das Produkt nicht kann)
<Ehrlich. Wird in Store-Texten und Launch-Beiträgen nicht verschwiegen.>

## Rechtlicher Rahmen
<Anbieter (Name/Anschrift laut Impressum), Preisangaben brutto?, Kleinunternehmer ja/nein, Datenerhebung ja/nein, KI-Anteile ja/nein. Details: `marketing-umbrella`.>

## Kanäle und Einreichungen
<Wo das Produkt gelistet ist oder werden soll; wer die Einreichung freigibt.>

## Annahmen, zu prüfen
-
```

## Regeln

- **Datei bleibt privat, solange Marktzahlen, Preise oder Strategie drinstehen.** In ein öffentliches Repo gehört nur eine bereinigte Fassung (ohne Umsatz, Finanzen, interne Pläne).
- **Eine Quelle der Wahrheit.** Ändert sich Zielgruppe oder Preis, wird zuerst diese Datei geändert, dann der Text, der daraus entsteht.
- **Keine Kontextdatei erfinden, wenn das Produkt noch keine Zielgruppe hat.** Dann zuerst `think` oder `brainstorm`, danach hier festhalten.
- **Mensch entscheidet** Positionierung und Preis; der Skill schlägt vor und belegt.

## Zusammenspiel

| Danach | Wofür |
|---|---|
| `store-listing-optimization` | Store-Eintrag, Suchbegriffe, Bilder |
| `open-source-launch` | Veröffentlichung eines Repos |
| `pricing-and-packaging` | Preis, Testphase, Upgrade-Momente |
| `seo-audit` | Auffindbarkeit der Webseite |
| `recent-voices-research` | Was Nutzer aktuell über das Thema sagen |
| `textproduction` | Ausformulierte Texte |

## Selbstaktualisierung

Neue Erkenntnisse (korrigierte Zielgruppe, neue Alternative) zuerst in der Kontextdatei nachziehen. Familie und Rechtswarnungen pflegt `marketing-umbrella`.

## Changelog

### 0.1.0 (2026-12-13)
- Erstfassung. Lückenschluss aus der Analyse der Marketing-Skill-Sammlung `coreyhaines31/marketingskills` (MIT, Kopf `64d38bd2457a`); Text eigenständig.
