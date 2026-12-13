---
name: research-agent
version: 0.3.0
type: tool
author: BACH Team
created: 2026-02-21
updated: 2026-12-13
description: "Use when conducting or validating academic research projects, gathering literature, or checking scientific claims (e.g. 'research state of the art', 'conduct literature review', 'verify citations and claims', /research-agent). Orchestrates a project-first research pipeline with live gates, PDF evidence, claim boundaries, and publication controls. Do NOT use for informal web searches without evidence standards."
standalone: true
anthropic_compatible: true
bach_compatible: true
bach_origin: true
category: research
tags: [pubmed, arxiv, literature-review, research, science]
language: en
status: active
dependencies: {'tools': [], 'services': [], 'protocols': [], 'python': []}
provenance: {'origin': 'bach', 'origin_path': 'MODULAR_AGENTS/ResearchAgent', 'origin_version': '0.1.0', 'origin_repo': 'github.com/ellmos-ai/bach', 'last_sync_from_origin': '2026-03-12', 'last_sync_to_origin': None, 'local_changes_since_sync': False}
---



<img src="banner.png" width="100%" alt="research-agent banner">

> **English** — Official English version of `research-agent`.


# Research Agent (English)

Modular research pipeline for scientific literature search.
Uses exclusively Python standard library (urllib, xml, json).

## Mathematical primary sources

For mathematics, theoretical computer science and mathematical physics, supplement the literature search with all three live checks. Search by theorem, object, missing estimate and synonyms.

1. **OpenAI** · Check the [catalogue](https://github.com/openai/math/blob/main/CONTENTS.md), [corrections and withdrawals](https://github.com/openai/math/blob/main/history.md), `lean/docs/<family>.md`, comparator statements, [research releases](https://openai.com/research/) and [standalone repositories](https://github.com/orgs/openai/repositories).
2. **Anthropic** · Check [Formal Math](https://github.com/anthropics/formal-math), [research releases](https://www.anthropic.com/research), [other repositories](https://github.com/orgs/anthropics/repositories) and linked author archives. Match the subproject’s challenge, solution and comparator configuration.
3. **Google DeepMind** · Search [PaperLib](https://github.com/google-deepmind/formal-papers) for lemmas and the matching `formal-papers-<year or period>` repository for titles and arXiv IDs under `arxiv/` or `other/`. Compare the original version, README divergences and `formalization.yaml` including `status.axioms` and `sorry_count`. A `@[megatheorem]` is an assumption. Check its use by the actual declaration with `#print axioms`. [Formal Conjectures](https://github.com/google-deepmind/formal-conjectures) also provides problem statements. PaperLib builds on community Mathlib.

Log date, query, URL, revision, statement, assumptions, verification and relevance for each source. Distinguish access failure from no match, announcements from manuscripts, statements from proofs, and independent checks from a successful build. Flag placeholders, circular dependencies and revisions of the same proof.

The CLI recognizes common English and German mathematics terms. Force this step with `--math`. Only `--execute` downloads indexes. It matches titles and families, project statements and PaperLib paths locally. Follow up in the original papers, year archives and standalone repositories. Leads remain pending until checked.

## Architecture

```
ResearchAgent (Orchestrator)
  sources/          Data sources (PubMed, arXiv)
    base.py         Article/SearchResult dataclasses, Source ABC
    pubmed.py       NCBI E-utilities (esearch + efetch)
    arxiv.py        arXiv Atom API
    math_releases.py  OpenAI Math, Anthropic Formal Math, PaperLib
  workflows/        Research workflows
    quick_search.py Quick search across multiple sources
    literature_review.py  literature review + optional mathematics step
```

## Usage as Python Library

```python
from scripts.agent import ResearchAgent

agent = ResearchAgent()

# Quick search (Deutsch)
result = agent.search("machine learning diagnostics", max_results=10)
print(result)

# Structured literature review (Deutsch)
plan = agent.create_review_plan("transformer architectures", years=3)
print(plan.total_articles, "articles found")

# Save result (Deutsch)
agent.save_result(result, "research_ml.md", fmt="markdown")
```

## Usage as CLI

```bash
python -m scripts search "quantum computing" --max-results 20
python -m scripts review "CRISPR gene editing" --years 5
python -m scripts review "Riemann Hypothesis" --math --execute
```

## Data Sources

| Source | API | Rate Limit | Access |
|--------|-----|------------|--------|
| PubMed | NCBI E-utilities | 3/s (without key), 10/s (with key) | Free |
| arXiv | Atom REST API | None documented | Free |

Extensible: New sources implement the `Source` ABC from `sources/base.py`.

## Extension

```python
from scripts.sources.base import Source, SearchResult

class MySource(Source):
    @property
    def name(self) -> str:
        return "my-source"

    def search(self, query, max_results=10, **kwargs):
        # Implement API query
        ...

    def get_article(self, article_id):
        ...

    def is_available(self) -> bool:
        return True
```

## BACH Notes

> Only relevant when used within BACH.

```python
from scripts.agent import ResearchAgent
agent = ResearchAgent(use_bach=True)  # Optional BACH integration
```

## Changelog

### 0.3.0 (2026-12-13)
- Added mathematical catalogue search with separate verification.

### 0.1.0 (2026-03-12)
- Migration from MODULAR_AGENTS/ResearchAgent to skill library
- PubMed + arXiv sources
- QuickSearch + LiteratureReview workflows
