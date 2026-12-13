"""Network-free checks for mathematics discovery in the literature workflow."""

import json
import unittest
from unittest.mock import patch

from .sources import math_releases as mr
from .sources.base import Article, SearchResult
from .workflows.literature_review import LiteratureReview

REF = "1" * 40


def catalogue(url):
    if url.endswith("/CONTENTS.md"):
        return ("**2 manuscripts covering 1 result families.**\n"
                "**384. Dedekind zeta.**\n"
                "&emsp;[Riemann Hypothesis](preprints/CAT(0)/paper.pdf)\n"
                "&emsp;[Notes](preprints/zeta/paper.pdf)\n")
    if url.endswith("/history.md"):
        return "# History\nCorrection to the Riemann manuscript"
    if url.endswith("/README.md"):
        return "| [zeta23/](zeta23/) | Riemann zeta zeros | Lean |"
    if url == mr.TREE + "main":
        return json.dumps({"tree": [{"path": "PaperLib", "sha": REF}]})
    if url == mr.TREE + REF + "?recursive=1":
        return json.dumps({"sha": REF, "truncated": False, "tree": [
            {"type": "blob", "path": "NumberTheory/RiemannZeta.lean"}]})
    raise AssertionError(url)


class CatalogueTests(unittest.TestCase):
    def test_search_is_local_and_links_are_quoted(self):
        rows = mr.search_catalogues(["Riemannsche Vermutung", "private topic"], get=catalogue)
        self.assertEqual([(r["status"], r["matched"]) for r in rows], [("ok", 1)] * 3)
        self.assertIn("CAT%280%29", rows[0]["hits"][0]["url"])
        self.assertEqual(len(rows[0]["history_matches"]), 1)

    def test_zero_and_failure(self):
        def read(url):
            if "anthropics" in url:
                raise TimeoutError("offline")
            return catalogue(url)
        rows = mr.search_catalogues(["unknownword"], get=read)
        self.assertEqual(rows[0]["matched"], 0)
        self.assertEqual(rows[1]["status"], "error")
        self.assertNotIn("matched", rows[1])
        self.assertEqual(rows[2]["matched"], 0)
        self.assertIn("fehlgeschlagen", "\n".join(mr.as_markdown(rows)))

    def test_partial_and_changed_formats(self):
        def read(url):
            if url.endswith("README.md"):
                return "new format"
            return catalogue(url).replace("false", "true").replace("2 manuscripts", "3 manuscripts")
        rows = mr.search_catalogues(["Riemann"], get=read)
        self.assertEqual([r["status"] for r in rows], ["partial", "error", "partial"])

    def test_unavailable_history_keeps_hits(self):
        def read(url):
            if url.endswith("history.md"):
                raise OSError("down")
            return catalogue(url)
        row = mr.search_catalogues(["zeta"], limit=1, get=read)[0]
        self.assertEqual((row["status"], row["matched"], len(row["hits"])), ("partial", 2, 1))
        self.assertIn("history_error", row)

    def test_review_uses_german_heading_and_counts_each_article_once(self):
        plan = LiteratureReview([]).create_plan("Riemann", math=True)
        a = Article("42", "One paper", [], "", "arXiv")
        b = Article("42", "Another paper", [], "", "PubMed")
        plan.steps[0].results = SearchResult("broad", "arXiv", [a], 1)
        plan.steps[1].results = SearchResult("specific", "combined", [a, b], 2)
        self.assertIn("## 1. Überblick", plan.to_markdown())
        self.assertEqual(plan.to_dict()["steps"][0]["phase"], "Überblick")
        self.assertEqual(plan.to_dict()["total_articles"], 2)
        self.assertEqual(plan.all_articles, [a, b])

    def test_planning_and_non_math(self):
        review = LiteratureReview([])
        with patch.object(mr, "search_catalogues") as search:
            for topic in ["P vs NP", "Yang–Mills", "Hodge", "Riemannsche Vermutung",
                          "BSD", "Navier–Stokes", "algebraic cycles", "MCSP"]:
                self.assertEqual(len(review.create_plan(topic).steps), 5)
            self.assertEqual(len(review.create_plan("Topic", math=True).steps), 5)
            plain = review.execute_plan(review.create_plan("clinical trial"))
            self.assertEqual(len(plain.steps), 4)
            search.assert_not_called()

    def test_manual_review_separate_from_articles(self):
        review = LiteratureReview([])
        with patch.object(mr, "search_catalogues",
                          return_value=mr.search_catalogues(["Riemann"], get=catalogue)) as search:
            plan = review.execute_plan(review.create_plan("Riemann"), additional_queries=["zeta"])
        search.assert_called_once_with(["Riemann", "zeta"], 10)
        self.assertEqual(plan.status, "in_progress")
        self.assertEqual(plan.total_articles, 0)
        self.assertEqual(plan.steps[2].status, "pending")
        self.assertEqual(len(plan.to_dict()["steps"][2]["catalogues"]), 3)
        self.assertIn("PaperLib", plan.to_markdown())
        json.dumps(plan.to_dict())


if __name__ == "__main__":
    unittest.main()
