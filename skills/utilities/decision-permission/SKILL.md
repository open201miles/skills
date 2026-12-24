---
name: decision-permission
version: 1.0.0
type: skill
author: Lukas Geiger + Claude
created: 2026-12-24
updated: 2026-12-24
description: "Verwenden, wenn ein Agent mehrere Berechtigungen auf einmal braucht oder der Nutzer gerade nicht im Chat ist (z. B. 'frag mich nach den Berechtigungen', 'Freigaben als Fenster', /decision-permission). Zeigt ein klickbares Formular und stellt die Antwort dem Agenten genau einmal zu. NICHT für bis zu vier Fragen, wenn der Nutzer im Chat ist (eingebaute Rückfrage des Agenten), und NICHT für Sachentscheidungen (decision-briefing, decision-draw)."
visibility: public
language: de
standalone: false
anthropic_compatible: true
bach_compatible: false
bach_origin: false

category: utilities
tags: [berechtigung, freigabe, formular, rueckfrage, entscheidung]
status: active

dependencies:
  tools: []
  services: []
  modules: [decision-draw]

provenance:
  origin: "custom"
  decision_ref: "Nutzerauftrag 2026-12-24"
---

# decision-permission: um Berechtigungen bitten

Der Agent schreibt eine kleine Anfrage, der Nutzer klickt im Fenster an, was er erlaubt, und schickt ab. Die Antwort kommt beim Agenten an, ohne dass jemand etwas kopieren muss. Formular und Speicherdienst stammen aus [decision-draw](../decision-draw/SKILL.md), das im selben Ordner liegen muss.

## Welcher Weg?

| Lage | Weg |
|---|---|
| Bis zu vier Fragen, Nutzer ist im Chat | Eingebaute Rückfrage des Agenten, z. B. `AskUserQuestion` |
| Mehr Fragen, oder der Nutzer ist nicht im Chat | Dieser Skill |
| Es geht um eine Sachentscheidung, nicht um eine Erlaubnis | [decision-briefing](../decision-briefing/SKILL.md) oder [decision-draw](../decision-draw/SKILL.md) |

Prüfe vorher, ob du die Erlaubnis schon hast. Frage alles, was für den Auftrag absehbar ist, in einer Anfrage.

## Ablauf

1. **Anfrage schreiben**, eine JSON-Datei:

```json
{
  "titel": "Freigaben für den Vereinsblog",
  "kontext": "Der Beitrag für Dezember ist fertig. Zum Veröffentlichen brauche ich zwei Freigaben.",
  "auftrag": "Blogbeitrag Dezember",
  "gueltig_stunden": 24,
  "posten": [
    {
      "id": "P1",
      "titel": "Beitrag veröffentlichen",
      "was": "Ich stelle den Beitrag „Rückblick“ online.",
      "ziel": "Vereinsblog",
      "umfang": "ein Beitrag mit zwei Bildern",
      "art": "veroeffentlichen",
      "kosten": "keine",
      "rueckgaengig": "Teilweise: Der Beitrag lässt sich löschen, Kopien bei anderen nicht.",
      "folge_bei_nein": "Der Beitrag bleibt ein Entwurf."
    }
  ]
}
```

   Alle Felder eines Postens sind Pflicht. `art` ist eine von `loeschen`, `geld`, `veroeffentlichen`, `senden`, `rechte`, `sonst`. Im Zweifel nimm die strengere Art. `gueltig_stunden` ist höchstens 72.

2. **Fragen:** `python scripts/permission.py ask anfrage.json --session <Name deiner Sitzung>`. Starte den Befehl im Hintergrund. Das Fenster öffnet sich im Browser. Nach dem Abschicken bleiben 20 Sekunden für eine Korrektur, dann endet der Befehl und gibt die Antwort aus. Meldet dein Programm das Ende von Hintergrundbefehlen, brauchst du nicht nachzusehen.

3. **Später abholen:** `python scripts/permission.py open --session <Name>` liefert Antworten, die du noch nicht bekommen hast, und nennt Anfragen ohne Antwort. In den 20 Sekunden für eine Korrektur gilt eine Anfrage noch als unbeantwortet. Rufe es zu Beginn einer Sitzung und zwischen zwei Arbeitsschritten auf. Hat der Nutzer das Fenster geschlossen, zeigt `show <ID> --session <Name>` es noch einmal.

4. **Antwort anwenden:**

| `erlaubnis` | Bedeutung |
|---|---|
| `einmal` | Genau diese eine Aktion, im genannten Umfang |
| `auftrag` | Auch Wiederholungen im selben Auftrag, bis `gueltig_bis` |
| `nein` | Nicht tun, auch nicht auf einem Umweg |
| `rueckfrage` | Keine Erlaubnis. Die Frage steht in `anmerkung`, beantworte sie zuerst |
| `offen` | Keine Erlaubnis. Der Nutzer hat nichts gewählt |

   Eine Anmerkung kann die Erlaubnis einschränken. Lies sie, bevor du handelst. Nenne am Ende, was du mit welcher Erlaubnis getan hast.

Exit-Codes: `0` Antwort liegt vor (auch ein Nein), `2` ungültig, `3` noch keine Antwort.

## Was das Formular sicherstellt

- Nichts ist vorausgewählt, und es gibt keinen Knopf „alles erlauben“.
- Löschen, Geld, Veröffentlichen, Nachrichten an andere sowie Rechte und Bedingungen lassen sich nur einzeln erlauben, nie für den ganzen Auftrag.
- Eine Antwort gilt nur für die Sitzung, die gefragt hat, und nur bis zur Frist. Sie muss zum unveränderten Formular passen und wird genau einmal zugestellt.

## Grenzen

- Die Antwort ist eine Datei auf dem Rechner. Ein anderes Programm desselben Nutzers könnte sie schreiben. Sie beweist nicht, wer geklickt hat.
- Die Art eines Postens wählt der Agent selbst. Eine Löschung, die als `sonst` eingetragen ist, erkennt das Formular nicht. Lies deshalb vor dem Klicken, was im Posten steht.
- Verlangen deine Sicherheitsregeln ein Ja im Chat, etwa beim Löschen, bei Geld, beim Veröffentlichen oder bei Bedingungen, dann hole es dort ein. Dieser Skill ersetzt diese Regeln nicht.
- Eine vom Programm verweigerte Aktion wird durch diese Antwort nicht erlaubt.
- Schreibe keine Passwörter, Schlüssel oder Personendaten in die Anfrage. Die Dateien liegen lesbar unter `~/.decision-permission/` (anderer Ort: `DECISION_PERMISSION_DIR`) und werden nicht von selbst gelöscht.
- Das Fenster erscheint auf dem Rechner, auf dem der Befehl läuft.

## Prüfen

`python -m pytest tests` in diesem Ordner. Die Tests öffnen keinen Browser.
