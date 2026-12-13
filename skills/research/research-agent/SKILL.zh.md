---
name: research-agent
version: 0.3.0
type: tool
author: BACH Team
created: 2026-02-21
updated: 2026-12-13
description: "当开展或验证学术研究项目、检索文献或核实科学论断时使用（例如 '调研研究现状'、'进行文献综述'、'核实引用与论据'、/research-agent）。编排具有实时关卡、PDF 证据、论点边界和出版控制的以项目为先的研究流程。切勿用于无严谨证据要求的非正式网络搜索。"
standalone: true
anthropic_compatible: true
bach_compatible: true
bach_origin: true
category: research
tags: [pubmed, arxiv, literature-review, research, science]
language: zh
status: active
dependencies: {'tools': [], 'services': [], 'protocols': [], 'python': []}
provenance: {'origin': 'bach', 'origin_path': 'MODULAR_AGENTS/ResearchAgent', 'origin_version': '0.1.0', 'origin_repo': 'github.com/ellmos-ai/bach', 'last_sync_from_origin': '2026-03-12', 'last_sync_to_origin': None, 'local_changes_since_sync': False}
---



<img src="banner.png" width="100%" alt="research-agent banner">

> **中文** — `research-agent` 官方中文版本。


# Research Agent (中文)

用于科学文献检索的模块化研究流水线。
完全仅使用 Python 标准库（urllib、xml、json）。

## 数学一手资料

数学、理论计算机科学和数学物理研究须检索以下三个来源及相关仓库。核对撤稿、更正、Lean 命题及假设、年度归档和论文原文。区分访问失败、无匹配结果和已验证的证明。记录检索词、日期、版本和适用范围。

- [OpenAI Math](https://github.com/openai/math/blob/main/CONTENTS.md) · [history.md](https://github.com/openai/math/blob/main/history.md) · [Research](https://openai.com/research/)
- [Anthropic Formal Math](https://github.com/anthropics/formal-math) · [Research](https://www.anthropic.com/research) · `Challenge.lean` / `Solution.lean` / `comparator.json`
- [Google DeepMind PaperLib](https://github.com/google-deepmind/formal-papers) · `formal-papers-<year>` · `formalization.yaml` · `status.axioms` · `sorry_count` · `@[megatheorem]` · `#print axioms` · [Formal Conjectures](https://github.com/google-deepmind/formal-conjectures)

请配合英文关键词使用 `--math`。只有 `--execute` 会下载索引。匹配的标题、项目和模块仍需逐项核实。

## 架构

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

## 作为 Python 库使用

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

## 作为 CLI 使用

```bash
python -m scripts search "quantum computing" --max-results 20
python -m scripts review "CRISPR gene editing" --years 5
python -m scripts review "Riemann Hypothesis" --math --execute
```

## 数据源

| 数据源 | API | 速率限制 | 访问权限 |
|--------|-----|----------|----------|
| PubMed | NCBI E-utilities | 3/s（无 API Key），10/s（有 API Key） | 免费 |
| arXiv | Atom REST API | 未记录 | 免费 |

可扩展：新数据源只需继承 `sources/base.py` 中的 `Source` 抽象基类（ABC）。

## 扩展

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

## BACH 说明

> 仅在 BACH 内部使用时相关。

```python
from scripts.agent import ResearchAgent
agent = ResearchAgent(use_bach=True)  # Optional BACH integration
```

## 变更日志

### 0.3.0 (2026-12-13)
- 新增三个数学目录的检索步骤。

### 0.1.0 (2026-03-12)
- 从 MODULAR_AGENTS/ResearchAgent 迁移至技能库
- PubMed + arXiv 数据源
- QuickSearch + LiteratureReview 工作流
