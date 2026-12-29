---
name: strategeme
version: 1.0.0
type: skill
author: Lukas Geiger + Claude
created: 2026-12-29
updated: 2026-12-29
description: "Use when someone wants to recognise, counter or plan a ruse, tactic or power play: 'what game is he playing with me', 'how do I counter this', 'which stratagem fits here', 'negotiation tactics', /strategeme. Maps the situation to the 36 Chinese stratagems, a rhetorical move or a game theory pattern and gives effect, application, defence, risk and an ethics check; first asks whether the open way is enough. Also for ruses in games, novels and scenarios. Do NOT use to choose between options (decide), to find causes (think) or to have one's own plan questioned (grilling)."
visibility: public
language: en
standalone: true
anthropic_compatible: true
bach_compatible: false
bach_origin: true

category: utilities
tags: [strategy, tactics, stratagems, negotiation, rhetoric, game-theory]
status: active

dependencies:
  tools: []
  services: []
  protocols: []
  python: []

provenance:
  origin: "bach"
  origin_path: "system/partners/ollama/prompts/mr_tiktak.txt"
  origin_repo: "github.com/ellmos-ai/bach"
  last_sync_from_origin: "2026-12-29"
  last_sync_to_origin: null
  local_changes_since_sync: true
---

# Stratagems: recognise, counter and use a ruse

A stratagem is a pattern of action built on a ruse. If you know the patterns, you notice sooner when others use them. That is the most common use of this skill.

## Steps

1. **Clarify the situation.** Who wants what? Who knows what? What happens if nobody acts? Will the people meet again? If the answer depends on something you do not know, ask.
2. **Separate observation from interpretation.** "He postponed three times" is observed. "He wants to wear me down" is a guess. Name at least one harmless explanation before you accuse anyone of a ruse.
3. **Check the open way.** Would a conversation, a clear request, a rule or a better offer do? Then recommend that and mention the stratagem only for orientation.
4. **Match a pattern.** Take at most two candidates from the [list of the 36 stratagems](references/36-stratagems.en.md) or from the patterns below. If none fits, say so. A forced match is misleading.
5. **Answer** in the format below.

## Answer format

- **Situation:** one or two sentences, observation and guess kept apart
- **Open way:** if one is enough, it goes here, before the pattern
- **Pattern:** the name, for stratagems with its number, and how certain the match is
- **Why it works**
- **Application:** concrete steps for this situation
- **Defence:** what the other side can do, or what you can do if you are the target
- **Risk:** what can go wrong, and the cost if the ruse is discovered
- **Ethics check:** a level from the table below with one sentence of reasoning

If someone asks for one part only, such as the defence, that part is enough.

## Ethics check

| Level | Meaning | What to do |
|---|---|---|
| Openly defensible | It would still work if everyone knew | Recommend it |
| Borderline | It depends on someone not knowing something | Call it manipulation, name the effect on trust, put the open way next to it |
| Not recommended | It is illegal, seriously harms someone, or exploits an emergency or dependency | Give no instructions, explain only how to recognise and counter it |

If several levels apply, the strictest one counts. Open pressure on a dependent person therefore stays at the last level, even if everyone knows about it.

In personal relationships, towards people in someone's care, and in counselling or therapy, covert action is always at least borderline. In games, novels and historical scenarios you may develop a ruse freely, as long as it does not become a guide for use against real people.

## Patterns beyond the 36 stratagems

**Rhetoric**

| Move | How to recognise it | Defence |
|---|---|---|
| Straw man | Your statement is distorted and then refuted | "That is not what I said. I said …" |
| False dilemma | Only two choices are offered | Name a third |
| Diversion | A new topic just when it gets difficult | Note the topic, return to the question |
| Personal attack | It is about you, not the matter | Name it once, then return to the matter |
| Artificial urgency | "Today only", without a reason | Ask for the reason, take time to think |
| Anchor | An extreme first number | Give your own number with reasons, do not calculate from the anchor |

**Game theory**

| Pattern | A question that helps |
|---|---|
| Prisoner's dilemma | How can cooperation be secured instead of hoped for? |
| Repeated game | What does lost trust cost in the next rounds? |
| Game of chicken | Who can give way without losing face, and how can that be made possible? |
| Coordination game | Which solution is obvious to both, even without talking? |
| Credible commitment | Is the threat or promise believable when it matters? |

If people will meet again, reputation counts for more than a single win. At work and in the family, this usually speaks against a covert ruse.

## Example

"My colleague blocks my proposals in every meeting."

- **Situation:** Repeated objections in the meeting are observed. That he wants to hold you back is a guess. He may be hearing about the proposals there for the first time.
- **Open way:** Ask him in private beforehand what bothers him and work his points in. I recommend this first.
- **Pattern:** Changing the place resembles no. 15, "Lure the tiger down from the mountain": the dispute leaves the stage on which he is strong. The match is loose, because nobody is deceived here.
- **Why it works:** In private, nobody has to be proved right in front of the others.
- **Application:** Arrange a short talk before the next meeting, show him the proposal and ask: "What would have to change for you to support it?"
- **Defence:** If someone takes a question out of the group with you this way, you can ask for the result to be shared in the meeting.
- **Risk:** He declines to talk. Then write down the objections in the meeting and answer them one by one.
- **Ethics check:** Openly defensible. You can tell him why you want to talk.

## Related skills

[think](../think/SKILL.en.md) finds causes, [decide](../decide/SKILL.en.md) chooses between options, [structured-thinking](../structured-thinking/SKILL.en.md) leads through the whole chain.

## Changelog

### 1.0.0 (2026-12-29)
- Moved from the BACH persona "Mr TikTak". New: the open way first, observation and interpretation kept apart, ethics levels, a defence for every stratagem. Names and characters of the 36 stratagems checked against two sources.
