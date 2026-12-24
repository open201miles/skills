---
name: decision-permission
version: 1.0.0
type: skill
author: Lukas Geiger + Claude
created: 2026-12-24
updated: 2026-12-24
description: "Use when an agent needs several permissions at once or the user is away from the chat (e.g. 'ask me for the permissions', 'approvals as a window', /decision-permission). Shows a clickable form and delivers the answer to the agent exactly once. NOT for up to four questions while the user is in the chat (use the agent's built-in question), and NOT for decisions on the matter itself (decision-briefing, decision-draw)."
visibility: public
language: en
standalone: false
anthropic_compatible: true
bach_compatible: false
bach_origin: false

category: utilities
tags: [permission, approval, form, question, decision]
status: active

dependencies:
  tools: []
  services: []
  modules: [decision-draw]

provenance:
  origin: "custom"
  decision_ref: "User request 2026-12-24"
---

# decision-permission: ask for permissions

The agent writes a short request, the user clicks what they allow and submits. The answer reaches the agent without anyone copying anything. The form and the local save service come from [decision-draw](../decision-draw/SKILL.en.md), which must be in the same folder. The form itself is in German.

## Which way?

| Situation | Way |
|---|---|
| Up to four questions, user is in the chat | The agent's built-in question, e.g. `AskUserQuestion` |
| More questions, or the user is away | This skill |
| A decision on the matter itself, not a permission | [decision-briefing](../decision-briefing/SKILL.md) or [decision-draw](../decision-draw/SKILL.en.md) |

First check whether you already have the permission. Put everything you can foresee for the task into one request.

## Steps

1. **Write the request**, a JSON file:

```json
{
  "titel": "Approvals for the club blog",
  "kontext": "The December post is ready. I need your approval to publish it.",
  "auftrag": "Blog post December",
  "gueltig_stunden": 24,
  "posten": [
    {
      "id": "P1",
      "titel": "Publish the post",
      "was": "I put the post 'Looking back' online.",
      "ziel": "club blog",
      "umfang": "one post with two pictures",
      "art": "veroeffentlichen",
      "kosten": "none",
      "rueckgaengig": "Partly: the post can be deleted, copies elsewhere cannot.",
      "folge_bei_nein": "The post stays a draft."
    }
  ]
}
```

   Every field of an item is required. `art` is one of `loeschen` (delete), `geld` (money), `veroeffentlichen` (publish), `senden` (message others), `rechte` (access rights or terms), `sonst` (other). If in doubt, take the stricter kind. `gueltig_stunden` (validity in hours) is at most 72.

2. **Ask:** `python scripts/permission.py ask request.json --session <name of your session>`. Start the command in the background. The window opens in the browser. After submitting, the user has 20 seconds for a correction. Then the command ends and prints the answer. If your program reports when background commands end, you don't have to check.

3. **Collect later:** `python scripts/permission.py open --session <name>` returns answers you haven't received yet and names requests without an answer. During the 20 seconds for a correction a request still counts as unanswered. Run it at the start of a session and between two steps of work. If the user closed the window, `show <ID> --session <name>` shows it again.

4. **Apply the answer:**

| `erlaubnis` | Meaning |
|---|---|
| `einmal` (once) | Exactly this one action, within the stated scope |
| `auftrag` (task) | Also repeats within the same task, until `gueltig_bis` |
| `nein` (no) | Don't do it, and don't work around it |
| `rueckfrage` (question) | No permission. The question is in `anmerkung`; answer it first |
| `offen` (open) | No permission. The user chose nothing |

   A note can narrow the permission. Read it before you act. At the end, say what you did with which permission.

Exit codes: `0` there is an answer (a no counts too), `2` invalid, `3` no answer yet.

## What the form ensures

- Nothing is preselected, and there is no "allow all" button.
- Deleting, money, publishing, messages to others, and rights or terms can only be allowed one by one, never for the whole task.
- An answer only counts for the session that asked, and only until the deadline. It must match the unchanged form and is delivered exactly once.

## Limits

- The answer is a file on the computer. Another program of the same user could write it. It doesn't prove who clicked.
- The agent chooses the kind of an item itself. The form doesn't notice a deletion that is marked `sonst`, so read what an item says before you click.
- If your safety rules require a yes in the chat, for example for deleting, money, publishing or terms, get it there. This skill doesn't replace those rules.
- This answer doesn't allow an action that your program refused.
- Don't put passwords, keys or personal data into the request. The files are readable under `~/.decision-permission/` (other place: `DECISION_PERMISSION_DIR`) and are not deleted automatically.
- The window appears on the computer that runs the command.

## Check

`python -m pytest tests` in this folder. The tests don't open a browser.
