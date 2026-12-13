---
name: research-agent
version: 0.3.0
type: tool
author: BACH Team
created: 2026-02-21
updated: 2026-12-13
description: "学術研究プロジェクトの実施・検証、文献調査、または科学的主張の確認を行う場合に使用する（例：'先行研究調査'、'文献レビューを実施'、'引用と主張を検証'、/research-agent）。ライブゲート、PDF根拠、主張境界、出版管理を備えたプロジェクト優先の研究パイプラインを実行する。根拠基準のない非公式なWeb検索には使用しない。"
standalone: true
anthropic_compatible: true
bach_compatible: true
bach_origin: true
category: research
tags: [pubmed, arxiv, literature-review, research, science]
language: ja
status: active
dependencies: {'tools': [], 'services': [], 'protocols': [], 'python': []}
provenance: {'origin': 'bach', 'origin_path': 'MODULAR_AGENTS/ResearchAgent', 'origin_version': '0.1.0', 'origin_repo': 'github.com/ellmos-ai/bach', 'last_sync_from_origin': '2026-03-12', 'last_sync_to_origin': None, 'local_changes_since_sync': False}
---



<img src="banner.png" width="100%" alt="research-agent banner">

> **日本語** — `research-agent` の公式日本語版。


# Research Agent (日本語)

科学文献検索のためのモジュール式研究パイプライン。
Python 標準ライブラリ（urllib, xml, json）のみを使用。

## 数学の一次資料

数学、理論計算機科学、数理物理の調査では、下記の三つの資料と関連リポジトリを検索する。撤回、訂正、Lean の命題と仮定、年別アーカイブ、原論文を照合する。アクセス失敗、該当なし、検証済みの証明を区別し、検索語、日時、版、適用範囲を記録する。

- [OpenAI Math](https://github.com/openai/math/blob/main/CONTENTS.md) · [history.md](https://github.com/openai/math/blob/main/history.md) · [Research](https://openai.com/research/)
- [Anthropic Formal Math](https://github.com/anthropics/formal-math) · [Research](https://www.anthropic.com/research) · `Challenge.lean` / `Solution.lean` / `comparator.json`
- [Google DeepMind PaperLib](https://github.com/google-deepmind/formal-papers) · `formal-papers-<year>` · `formalization.yaml` · `status.axioms` · `sorry_count` · `@[megatheorem]` · `#print axioms` · [Formal Conjectures](https://github.com/google-deepmind/formal-conjectures)

英語の検索語と `--math` を使用する。索引は `--execute` 指定時のみ取得する。該当する論文名、プロジェクト、モジュールは個別に検証する。

## アーキテクチャ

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

## Python ライブラリとしての使用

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

## CLI としての使用

```bash
python -m scripts search "quantum computing" --max-results 20
python -m scripts review "CRISPR gene editing" --years 5
python -m scripts review "Riemann Hypothesis" --math --execute
```

## データソース

| データソース | API | レート制限 | アクセス |
|--------------|-----|------------|----------|
| PubMed | NCBI E-utilities | 3回/秒（キーなし）、10回/秒（キーあり） | 無料 |
| arXiv | Atom REST API | ドキュメント記載なし | 無料 |

拡張可能: 新しいデータソースは `sources/base.py` の `Source` ABC を実装します。

## 拡張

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

## BACH に関する注記

> BACH 内で使用する場合にのみ関連します。

```python
from scripts.agent import ResearchAgent
agent = ResearchAgent(use_bach=True)  # Optional BACH integration
```

## 変更履歴

### 0.3.0 (2026-12-13)
- 数学の三つのカタログを検索対象に追加。

### 0.1.0 (2026-03-12)
- MODULAR_AGENTS/ResearchAgent からスキルライブラリへの移行
- PubMed + arXiv データソース
- QuickSearch + LiteratureReview ワークフロー
