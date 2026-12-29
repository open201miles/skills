# <Spielname> — KONZEPT (Game Design Document)

## Vision
<1–2 Sätze: Was ist das Spiel, und warum spielt man es?>

## Genre / Vorbild
<z. B. Sci-Fi Base Builder; Vorbild: Clash of Clans im Alien-Setting>

## Zielgruppe
<Alter, Plattform-Schwerpunkt (Mobile/PC), Spielertyp>

## Kern-Mechaniken (max. 3–4)
1.
2.
3.

## Gameplay-Loop
<Was tut der Spieler Minute für Minute? Welche Schleife hält ihn dabei?>

## Spielmodi / Zeitformate
<falls relevant — z. B. Classic / Ranked / Creative; Bullet / Blitz / Rapid>

## USP
<Was macht dieses Spiel anders/besser als bestehende im Genre?>

## Zusammen spielen
<Spielarten allein und mit anderen; Plätze je Server mit Begründung; was gilt, wenn jemand allein ist oder mitten in der Runde kommt oder geht>

## Warum man wiederkommt
<Ein bis zwei Gründe, z. B. Aufgabe des Tages, Strecke der Woche, etwas Eigenes, das wächst. Wer einen Tag auslässt, verliert nichts.>

## Was gespeichert wird
| Was | Wann gespeichert | Was bei einem Absturz verloren geht |
|---|---|---|
| | | |

## Bedienung und Anzeige
<Woraus besteht die Anzeige in dieser Spielwelt, z. B. Holzschild oder Armaturenbrett? Was sieht man ständig, was nur bei Bedarf? Knöpfe am Handy mindestens 44 Pixel.>

## Welt, Figuren, Ton
<Stil, Farben, Licht; woran man jede Figur erkennt; Musik je Ort. Herkunft und Rechte jedes Assets in einer eigenen Tabelle führen, Store-Modelle vor Gebrauch auf Schadcode prüfen.>

## Sprachen
<Welche Sprachen von Anfang an, z. B. Deutsch und Englisch, auch im Store; Name und Kurzbeschreibung je Sprache>

## Einnahmen
Grundsatz: Alles Spielbare ist kostenlos. Verkauft wird, was schön aussieht, was man verschenkt und was Platz für eigene Ideen gibt.

| Artikel | Art (Aussehen / Geschenk / Bauplatz) | Wer sieht es | Auch mit Spielwährung? | Preis |
|---|---|---|---|---|
| | | | | |

Nie: Spielvorteile, fehlende Inhalte ohne Kauf, bezahlter Zufall, Zeitdruck, Kaufaufforderungen an Kinder.

## Technik / Architektur
- Stack: Rojo / rokit (Rojo, Lune, Wally), Framework (z. B. Knit)
- Mapping: flach | verschachtelt
- Grobe Code-Struktur: shared (Config, GameEnums, *Defs) · server (Main + *Manager) · client · gui

## Live-Ops-Plan
<Update-Rhythmus (Ziel: alle 2–4 Wochen), geplante Events/Seasons>

## Nächste Schritte
- [ ] Backend: Config → GameEnums → *Defs → Main.server → *Manager
- [ ] Frontend: GameClient → HUD
- [ ] Greybox-Playtest (Gameplay zuerst)
- [ ] Asset-Upgrade (eigene Modelle oder geprüfte Store-Assets, Herkunft notiert)
- [ ] Zweite Sprache im Bild geprüft
- [ ] Persona-Blindtests
- [ ] Store-Seite; Käufe erst nach Freigabe einschalten

## Bekannte Bugs / Offene Punkte
-
