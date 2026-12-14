---
name: marketing-umbrella
version: 0.1.1
type: skill
author: Ocean Contributors
created: 2026-12-13
updated: 2026-12-13
description: "Verwenden, wenn bei Marketing, Launch, Store-Eintrag, Preis, SEO oder Nutzerstimmen unklar ist, welcher Skill passt, oder wenn deutsche Rechtsgrenzen berührt sind (z. B. 'Marketing für mein Produkt', 'welcher Marketing-Skill', 'darf ich diese Mail schicken', /marketing-umbrella). Routet zur Skill-Familie und nennt feste Rechtswarnungen mit Quelle. NICHT verwenden für Rechtsberatung."
category: production
tags: [marketing, umbrella, routing, uwg, tdddg, impressum, kennzeichnung, ki-verordnung, meta]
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
  protocols: [product-marketing-context, store-listing-optimization, open-source-launch, pricing-and-packaging, seo-audit, recent-voices-research, community-outreach, textproduction, llm-text-hygiene]
  python: []
provenance:
  origin: "custom"
  origin_path: "skills/production/marketing-umbrella/"
  origin_version: "0.1.0"
---

# Marketing — Umbrella

## Zweck

Einstiegspunkt für die Marketing-Familie dieser Bibliothek. Er **sortiert** (welcher Skill für welche Aufgabe) und **warnt** (feste deutsche Rechtsgrenzen, mit Quelle). Er ersetzt weder die Mitglieder noch Rechtsberatung. Die Marketing-Sammlungen aus dem Netz (53 Skills in `coreyhaines31/marketingskills`, `claude-seo`, `instagram-skills`) sind **nicht einzeln installiert**, weil jede Beschreibung dauerhaft Kontext kostet; sie liegen als Nachschlagewerke bereit und werden nur über diese Umbrella oder über die Mitglieder angesprochen.

## Mitglieder und Routing

| Aufgabe | Skill |
|---|---|
| Zielgruppe, Positionierung, Ton einmal festhalten | `/product-marketing-context` (**immer zuerst**) |
| Store-Eintrag, Suchbegriffe, Bilder, Trailer | `/store-listing-optimization` |
| Open-Source-Projekt veröffentlichen und bekannt machen | `/open-source-launch` |
| Preis, Pakete, Testphase, Upgrade-Momente, Preisangabe | `/pricing-and-packaging` |
| Webseite auf Auffindbarkeit und KI-Zitierfähigkeit prüfen | `/seo-audit` |
| Was Nutzer in den letzten Wochen sagen | `/recent-voices-research` |
| In Foren und Threads Lösungen empfehlen (Mensch gibt frei) | `/community-outreach` |
| Texte ausformulieren (Beiträge, Artikel, Social) | `/textproduction` |
| Text von Maschinen-Mustern befreien | `/llm-text-hygiene` |
| Entscheidung zwischen Optionen (Preis, Kanal) | `/decide` |

> Routing-Regel: **erst Kontext** → dann das Ziel (Store, Launch, Preis, Webseite) → dann Texte → vor jeder Veröffentlichung **die Rechtswarnungen unten lesen**. **Der Mensch gibt jede Veröffentlichung und jede Einreichung frei.**

## Nachschlagewerke (nicht installiert, nur Lesestoff)

Liegen lokal bei den Betreibern der Bibliothek (nicht im öffentlichen Repo, mit Herkunft, Commit und Lizenztext); öffentlich bei den genannten Autoren auf GitHub:

- `marketingskills` (Corey Haines, MIT): für `aso`, `launch`, `directory-submissions`, `pricing`, `paywalls`, `offers`, `seo-audit`, `ai-seo`, `schema`, `customer-research`.
- `claude-seo` (AgriciDaniel, MIT): Tiefe zu Audit, technischer SEO und KI-Sichtbarkeit; Erweiterungen für Bezahl-Dienste sind nicht Teil der Nutzung.
- `instagram-skills` (Sergey Bulaev, MIT): Hook-Bewertung, Karussells, Wiederverwertung; ein eigener Instagram-Skill ist nicht angelegt, weil kein belegter Bedarf besteht.

**Nicht übernehmen:** `cold-email`, `prospecting`, `sms`, `sales-enablement` und alles, was auf US-Recht (CAN-SPAM u. ä.) und Kaltansprache setzt; das gilt in Deutschland nicht (siehe Warnung 1). Auch Tracking- und Cookie-Hinweise aus US-Sammlungen sind kein Ersatz für Warnung 2.

## Rechtswarnungen (fest, Deutschland/EU; Quellen Stand 2026-12-13)

Diese Punkte sind **Quellenhinweise, keine Rechtsberatung**. Bei Unsicherheit eine Rechtsberatung fragen.

**1. E-Mail-, Telefon- und Fax-Werbung (§ 7 UWG).** Werbung mit Telefonanruf gegenüber Verbrauchern ohne vorherige ausdrückliche Einwilligung ist stets unzumutbar belästigend; ebenso Werbung mit automatischer Anrufmaschine, Fax oder **elektronischer Post ohne vorherige ausdrückliche Einwilligung** (§ 7 Abs. 2 Nr. 1 und 2). Auch Nachrichten mit verschleierter Absenderidentität oder ohne gültige Abmeldeadresse sind unzulässig (Nr. 3). **Ausnahme für Bestandskunden** nur bei allen vier Voraussetzungen: Adresse beim Verkauf erhalten, nur für eigene ähnliche Waren oder Dienstleistungen, kein Widerspruch, klarer Hinweis auf Widerspruchsrecht bei Erhebung und jeder Verwendung (§ 7 Abs. 3). → **Kein Cold-E-Mailing** aus den US-Sammlungen übernehmen; Newsletter nur mit nachweisbarer Einwilligung. Quelle: gesetze-im-internet.de/uwg_2004/__7.html.

**2. Tracking, Cookies und ähnliche Technik (§ 25 TDDDG, DSGVO).** Speichern von Informationen im Endgerät des Nutzers oder Zugriff darauf ist nur nach **Einwilligung auf Grundlage klarer und umfassender Informationen** zulässig, die Einwilligung richtet sich nach der Verordnung (EU) 2016/679; Ausnahmen gelten, wenn es **unbedingt erforderlich** ist, um einen vom Nutzer ausdrücklich gewünschten Dienst bereitzustellen (§ 25 Abs. 1 und 2). → Analyse-, Werbe- und Einbettungsdienste nicht ohne Einwilligungslösung einbinden; Vorschläge aus Marketing-Sammlungen (Pixel, Retargeting, A/B-Test-Cookies) vorher dagegen prüfen. Quelle: gesetze-im-internet.de/ttdsg/__25.html.

**3. Impressum (§ 5 DDG).** Wer geschäftsmäßige, in der Regel entgeltliche digitale Dienste anbietet, hat Name und Anschrift, Angaben zur schnellen elektronischen Kontaktaufnahme einschließlich E-Mail-Adresse und weitere Angaben (u. a. Register, Aufsichtsbehörde, wo einschlägig) **leicht erkennbar, unmittelbar erreichbar und ständig verfügbar** zu halten (§ 5 Abs. 1). → Jede Produktseite, jeder Shop und jede Landingpage braucht ein erreichbares Impressum, bevor beworben wird. Quelle: gesetze-im-internet.de/ddg/__5.html.

**4. Werbung als Werbung kennzeichnen (§ 5a Abs. 4 UWG).** Unlauter handelt, wer den **kommerziellen Zweck** einer geschäftlichen Handlung nicht kenntlich macht, wenn er sich nicht unmittelbar aus den Umständen ergibt und geeignet ist, eine geschäftliche Entscheidung zu beeinflussen; ein Entgelt oder eine ähnliche Gegenleistung wird vermutet, wenn der Handelnde nicht glaubhaft macht, dass es keine gab (Abs. 4). → Empfehlungen, Rezensionen und Beiträge mit Gegenleistung klar als Werbung zeigen; **keine gekauften oder erfundenen Bewertungen**. Quelle: gesetze-im-internet.de/uwg_2004/__5a.html.

**5. KI-Inhalte kennzeichnen (Art. 50 KI-Verordnung, VO (EU) 2024/1689).** Anbieter von KI-Systemen, die synthetische Audio-, Bild-, Video- oder Textinhalte erzeugen, haben die Ausgaben **maschinenlesbar zu kennzeichnen** (Abs. 2); **Betreiber** von Systemen, die Bild-, Ton- oder Videoinhalte erzeugen oder manipulieren, die ein Deepfake sind, müssen die künstliche Erzeugung offenlegen (Abs. 4; bei offensichtlich künstlerischen, kreativen, satirischen oder fiktionalen Werken in geeigneter, das Werk nicht störender Form). Für **veröffentlichte Texte zur Information über Angelegenheiten von öffentlichem Interesse** besteht die Offenlegungspflicht **nicht**, wenn der Text einer menschlichen Überprüfung oder redaktionellen Kontrolle unterzogen wurde und eine Person die redaktionelle Verantwortung trägt (Abs. 4). Pflichten betreffen je nach Rolle Anbieter oder Betreiber. Grundfassung ist die im Amtsblatt veröffentlichte (12.7.2024). **Geändert durch den KI-Omnibus:** Verordnung (EU) 2026/1744 vom 8.7.2026 (Amtsblatt Reihe L, 24.7.2026; in Kraft am dritten Tag nach Veröffentlichung, also 27.7.2026) fügt in Art. 111 einen Abs. 4 an: Anbieter von KI-Systemen, die synthetische Audio-, Bild-, Video- oder Textinhalte erzeugen und **vor dem 2.8.2026** in Verkehr gebracht wurden, müssen Art. 50 Abs. 2 bis zum **2.12.2026** einhalten (Altsysteme). Außerdem wird Art. 50 Abs. 7 (Verhaltenskodizes, Durchführungsrechtsakt nur noch bei unzureichendem Kodex) neu gefasst; der Wortlaut von Abs. 2 und Abs. 4 bleibt unverändert, ebenso der allgemeine Anwendungsbeginn der Verordnung (2.8.2026). Stand der Prüfung 2026-12-13, spätere Änderungen sind nicht geprüft. Praxis dieser Bibliothek: kurzer, freiwilliger Herkunftsvermerk (siehe `open-source-launch`, Abschnitt „KI-Herkunftsvermerk“). Quellen: [VO (EU) 2024/1689, Art. 50](https://eur-lex.europa.eu/eli/reg/2024/1689/oj); [VO (EU) 2026/1744 (Digital-Omnibus zur KI), Art. 1 Nr. 20 und Nr. 39, Art. 4](https://eur-lex.europa.eu/eli/reg/2026/1744/oj).

**6. Preisangaben (PAngV) und Kleinunternehmer (UStG).** Gesamtpreis einschließlich Umsatzsteuer, Hinweis auf § 19 UStG bei Kleinunternehmern → Details und Quellen in `pricing-and-packaging`.

**7. Plattformregeln.** Store-, Forums- und Listenregeln (Microsoft Store, Hacker News, awesome-Listen, MCP-Register) → in den jeweiligen Skills mit Quelle; vor jeder Einreichung neu lesen.

## Gemeinsame Konventionen

- **Belegt statt behauptet:** keine Zahl, kein „Nr. 1“, kein Nutzerzitat ohne Quelle. Produktaussagen nur, soweit der Code sie trägt.
- **Privates bleibt privat:** Umsätze, Finanzen, interne Pläne nicht in öffentliche Repos, Listings oder Beiträge.
- **Einreichungstabelle** (Ziel, Text, Regeln gelesen, Freigabe, Datum, Ergebnis) in jedem Skill, der etwas einreicht.
- **Kein automatisches Posten.** Veröffentlichen ist ein Handgriff des Menschen.

## Selbstaktualisierung

Rechtsquellen ändern sich: Daten der Abfrage nachführen, abweichende Fassungen hier eintragen. Neue Marketing-Skills in der Tabelle ergänzen, nicht als Einzelskill verteilen, solange ihre Beschreibung dauerhaft Kontext kostet. Familienpflege: `skill-family-care`.

## Changelog

### 0.1.1 (2026-12-13)
- Art. 50 KI-VO: Änderung durch VO (EU) 2026/1744 nachgetragen (Übergangsfrist Altsysteme bis 2.12.2026, Abs. 7 neu gefasst), mit Amtsblatt-Quelle.

### 0.1.0 (2026-12-13)
- Erstfassung. Familien-Router mit festen Rechtswarnungen (§ 7 UWG, § 25 TDDDG, § 5 DDG, § 5a UWG, Art. 50 KI-VO) und Verweis auf die Nachschlagewerke.
