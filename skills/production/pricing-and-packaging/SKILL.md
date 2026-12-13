---
name: pricing-and-packaging
version: 0.1.0
type: skill
author: Ocean Contributors
created: 2026-12-13
updated: 2026-12-13
description: "Verwenden, wenn Preis, Paketzuschnitt oder Testphase eines Produkts festgelegt werden sollen (z. B. 'was soll das kosten', 'Freemium oder Testphase', 'Preise im Store setzen', 'wann zur Bezahlung auffordern', /pricing-and-packaging). Prüft Preisangaben nach PAngV, Kleinunternehmerhinweis, Store-Preisstufen, Upgrade-Momente. NICHT verwenden für Steuer- oder Rechtsberatung."
category: production
tags: [preis, pricing, paketierung, freemium, testphase, pangv, kleinunternehmer, store, upgrade]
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
  protocols: [product-marketing-context, marketing-umbrella, decide]
  python: []
provenance:
  origin: "custom"
  origin_path: "skills/production/pricing-and-packaging/"
  origin_version: "0.1.0"
---

# Preis und Paketzuschnitt

## Zweck

Ein Preis ist eine Aussage über den Nutzen und eine Rechtsangabe. Dieser Skill hilft, **einen Preis zu wählen, aus dem man lernen kann**, die Pakete so zu schneiden, dass der Unterschied verständlich ist, und die Preisangabe in Deutschland korrekt zu zeigen. Er trifft die Entscheidung nicht: Preis, Steuerstatus und Laufzeit entscheidet der Mensch (bei mehreren Zielkonflikten mit `decide`). **Keine Steuer- oder Rechtsberatung;** Rechtsangaben sind Quellenhinweise, bei Unsicherheit Steuerberatung oder Rechtsberatung fragen.

Zuerst `product-marketing-context` lesen (Zielgruppe, Alternativen, Kleinunternehmer ja/nein).

## Schritt 1: Wertmaßstab und Pakete

1. **Wofür zahlt jemand?** Pro Gerät, pro Person, pro Nutzung, einmalig, Abo. Der Maßstab sollte mit dem wachsen, was der Nutzer als Nutzen erlebt (Aufgaben erledigt, Dateien, Projekte), nicht mit Verwaltungsmerkmalen.
2. **Zwei bis drei Pakete.** Unterschiede in einer Zeile sagen können („mit X statt ohne X“). Mehr als drei Pakete verwirren, solange es keine belegten Kundengruppen dafür gibt.
3. **Erster Preis = Lernpreis.** Einen Preis wählen, der groß genug ist, um Zahlungsbereitschaft zu zeigen, und ihn nach Daten verändern. Keine erfundene „Marktstudie“; Preisforschung (z. B. Van-Westendorp-Fragen, MaxDiff) nur mit echten Befragten.
4. **Alternativen und Untergrenze.** Was kostet die Alternative, einschließlich „selbst machen“? Preis nicht unter den eigenen Betriebskosten (Store-Gebühr, Support, Hosting) ansetzen; Zahlen aus der Buchhaltung, nie geschätzt.

Nachschlagewerke zur Vertiefung: `pricing`, `paywalls`, `offers` aus `coreyhaines31/marketingskills` (MIT, Kopf `64d38bd2457a`).

## Schritt 2: Preisangabe nach deutschem Recht

Stand der Quellen 2026-12-13, Texte von `gesetze-im-internet.de`.

- **Gesamtpreis.** Wer Verbrauchern Waren oder Leistungen anbietet oder mit Preisen wirbt, hat den **Gesamtpreis** anzugeben, den Preis **einschließlich Umsatzsteuer und sonstiger Preisbestandteile** (§ 3 Abs. 1 und § 2 Nr. 3 PAngV). Wird ein Preis aufgegliedert, ist der Gesamtpreis hervorzuheben (§ 3 Abs. 3). Angaben müssen dem Angebot eindeutig zuzuordnen sowie leicht erkennbar und deutlich lesbar sein (§ 1 Abs. 3).
- **Preisermäßigung.** Bei der Bekanntgabe einer Preisermäßigung **für eine Ware** ist der niedrigste Gesamtpreis der letzten 30 Tage anzugeben (§ 11 PAngV). Der Wortlaut nennt „Ware“; **ob und wie das für rein digitale Produkte gilt, ist hier nicht belegt** → Streichpreise („statt 19 €“) nur mit belegbarem früheren Preis und nach rechtlicher Prüfung.
- **Kleinunternehmer.** Umsätze sind steuerfrei, wenn der Gesamtumsatz im Vorjahr 25.000 € nicht überschritten hat und im laufenden Jahr 100.000 € nicht überschreitet (§ 19 Abs. 1 UStG; Verzicht möglich und für mindestens fünf Jahre bindend, § 19 Abs. 3). Rechnungen müssen das Entgelt in einer Summe **mit Hinweis auf die Steuerbefreiung für Kleinunternehmer (§ 19 UStG)** enthalten, dazu Name und Anschrift beider Seiten, Steuernummer oder Kleinunternehmer-Identifikationsnummer, Datum und Leistung (§ 34a UStDV). Eigene Preisseiten zeigen dann den Endpreis; ein Hinweis „Preis ohne Umsatzsteuer gemäß § 19 UStG“ klärt die Lage. **Ob der Kleinunternehmerstatus für den Einzelfall gilt, entscheidet das Finanzamt.**
- **Store-Verkauf und Steuern.** Microsoft unterscheidet je Verkaufsland „Publisher/Developer-Managed“, „Microsoft-Managed“ und „Reseller“. In den von Entwicklern verwalteten Ländern liegen Registrierung, Steuerberechnung und Abführung bei dir, in Microsoft-verwalteten Ländern übernimmt Microsoft Teile davon. Seite „Tax responsibilities for Microsoft Marketplace publishers“ lesen, bevor Länder freigeschaltet werden.
- **Abo über eigene Webseite.** Wer Verbrauchern auf der Webseite ein entgeltliches Dauerschuldverhältnis anbietet, braucht eine **Kündigungsschaltfläche** mit eindeutiger Beschriftung (§ 312k BGB; Ausnahmen im Gesetz). Im Store verwaltet der Store die Abos; diese Pflicht betrifft den eigenen Webshop.

## Schritt 3: Store-Preisstufen und Testphase

- **Microsoft Store:** Grundpreis „Free“ oder eine der verfügbaren Preisstufen; Preisänderungen lassen sich planen. **Testphase:** zeitlich begrenzt (1, 7, 15 oder 30 Tage) oder unbegrenzt, jeweils mit Start- und Enddatum; Begrenzungen der Funktionen baut die App selbst ein. Quelle: Microsoft Learn, „Set app pricing and availability“, Stand 2026-10-14.
- **Freemium oder Testphase?** Freemium, wenn der Grundnutzen dauerhaft kostenlos sein soll und ein klarer, größerer Nutzen hinter der Bezahlstufe liegt; zeitbegrenzte Testphase, wenn der Nutzen schnell erlebbar ist (Tage) und der Kauf folgt, sobald er erlebt wurde. Entscheidung dem Menschen vorlegen mit je einem belegten Grund.
- **Andere Stores:** Preisstufen und Gebühren von Apple und Google hier nicht belegt → offizielle Seiten prüfen.

## Schritt 4: Upgrade-Momente

Zur Bezahlung auffordern, **nachdem** der Nutzer Nutzen erlebt hat: beim Erreichen einer Grenze, bei einer Funktion der Bezahlstufe, beim Ablauf der Testphase. Nicht beim ersten Start, nicht mitten in einer Aufgabe, nicht bei Fehlern. Die Aufforderung nennt, was freigeschaltet wird, was es kostet (Gesamtpreis), wie man ablehnt; ein „Nein“ wird respektiert und nicht bei jedem Start wiederholt. Dark Patterns (versteckte Ablehnung, Zeitdruck ohne reale Frist, vorausgewählte Abos) nicht vorschlagen. Vorlage der Prüfung: `paywalls` (Nachschlagewerk).

## Ausgabe

Eine Tabelle der Pakete (Name, Preis brutto, Abrechnung, Unterschied in einer Zeile, Zielgruppe), die rechtlichen Hinweise für Preisangabe und Rechnung, die Upgrade-Momente mit Auslöser, und offene Entscheidungen für den Menschen.

## Selbstaktualisierung

Preis- und Steuerangaben altern: Quellen vor Anwendung neu lesen, Datum eintragen. Neue Erfahrungen aus Käufen in `MARKETING-KONTEXT.md`.

## Changelog

### 0.1.0 (2026-12-13)
- Erstfassung. Rechtsquellen: PAngV §§ 1–3, 11; UStG § 19; UStDV § 34a; BGB § 312k; Microsoft Learn (Preis und Testphase, Steuerverantwortung). Aufbau angelehnt an `pricing` und `paywalls` (`coreyhaines31/marketingskills`, MIT), Text eigenständig.
