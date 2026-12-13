"""Discover mathematical source material. Catalogue hits are never proof verdicts.

Only fetch public indexes. Match the user's words locally. Do not send project
names, private hypotheses or arXiv queries to GitHub. No downloaded code runs.
"""

import json
import re
import unicodedata
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPException
from urllib.parse import quote
from urllib.request import Request, urlopen

OA = "https://github.com/openai/math"
ANT = "https://github.com/anthropics/formal-math"
GOOGLE = "https://github.com/google-deepmind/formal-papers"
TREE = "https://api.github.com/repos/google-deepmind/formal-papers/git/trees/"
RAW = "https://raw.githubusercontent.com/"
HISTORY = OA + "/blob/main/history.md"
PHASE = "Mathematische Primärquellen"
CHECK = (
    "OpenAI Math, Anthropic Formal Math und Google DeepMind PaperLib prüfen. "
    "Die Kataloge sind zeitlich ungefiltert. Nach der Suche Originalfassung, "
    "Korrekturen, Jahresarchive, Aussagen, Axiome und unabhängige Prüfung belegen."
)

_MATH = re.compile(
    r"\b(?:math(?:ematic\w*|emati[kq]\w*|lib)?|theorem\w*|beweis\w*|proofs?|"
    r"vermutung\w*|conjecture\w*|algebra\w*|arithmet\w*|zahlentheorie|number theory|"
    r"riemann\w*|erh|grh|rh|hodge|dedekind|selmer|zeta\w*|birch|bsd|navier|"
    r"yang mills|mass gap|komplexität\w*|complexity theory|computational complexity|"
    r"p (?:vs |versus |ungleich )?np|mcsp|sat|lean4?)\b", re.I
)
_ALIASES = {
    "riemannsche": {"riemann"}, "riemannschen": {"riemann"},
    "rh": {"riemann", "zeta"}, "grh": {"riemann", "dedekind"},
    "erh": {"dedekind", "riemann"}, "bsd": {"birch", "swinnerton", "selmer"},
    "np": {"complexity", "sat", "circuit"}, "mcsp": {"circuit", "complexity"},
    "elliptische": {"elliptic"}, "massenlücke": {"mass", "gap"},
    "vierdimensionale": {"dimensional"}, "primzahlen": {"primes"},
}
_SKIP = set("the and for von und der die das des ein eine einer über with "
            "proof proofs theorem hypothesis beweis vermutung conjecture math mathematics".split())


def _plain(value):
    return re.sub(r"[\W_]+", " ", unicodedata.normalize("NFKC", value)).strip().casefold()


def is_math(topic):
    return bool(_MATH.search(_plain(topic)))


def _get(url):
    req = Request(url, headers={"User-Agent": "research-agent/math-index"})
    limit = 24 * 1024 * 1024
    with urlopen(req, timeout=25) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Katalog zu groß, manuell prüfen")
    return data.decode("utf-8")


def _openai(get):
    data = get(RAW + "openai/math/main/CONTENTS.md")
    entries = []
    family = ""
    for line in data.splitlines():
        if re.search(r"\*\*\d{3,}\. ", line):
            family = line
        m = re.match(r"&emsp;\[(.+)\]\((preprints/[^\s]+\.pdf)\)", line)
        if m:
            title, path = m.groups()
            entries.append((title, OA + "/blob/main/" + quote(path), family))
    declared = re.search(r"(\d+) manuscripts covering", data)
    partial = bool(declared and int(declared[1]) != len(entries))
    # Tie-break in favour of newer, higher numbered families.
    entries.reverse()
    return entries, "SHA256 " + sha256(data.encode()).hexdigest(), partial


def _anthropic(get):
    data = get(RAW + "anthropics/formal-math/main/README.md")
    entries = []
    for line in data.splitlines():
        m = re.match(r"\|\s*\[.*?\]\(([\w-]+/)\)\s*\|\s*(.*?)\s*\|", line)
        if m:
            folder, statement = m.groups()
            entries.append((folder.rstrip("/") + " · " + statement,
                            ANT + "/tree/main/" + folder, ""))
    partial = len(entries) != len(re.findall(r"^\|\s*\[", data, re.M))
    return entries, "SHA256 " + sha256(data.encode()).hexdigest(), partial


def _google(get):
    # The entire repo tree can be truncated before the final topics.
    root = json.loads(get(TREE + "main"))
    pointer = next((o for o in root["tree"] if o["path"] == "PaperLib"), {})
    ref = pointer.get("sha", "")
    if not re.fullmatch("[0-9a-f]{40,64}", ref):
        raise ValueError("PaperLib-Baum fehlt")
    tree = json.loads(get(TREE + ref + "?recursive=1"))
    if tree["sha"] != ref:
        raise ValueError("Abweichende PaperLib-Revision")
    entries = []
    for item in tree["tree"]:
        path = item["path"]
        if item["type"] == "blob" and path.endswith(".lean"):
            entries.append((path, GOOGLE + "/blob/main/PaperLib/" + quote(path), ""))
    return entries, "Git tree " + ref, bool(tree["truncated"])


def _rank(entries, queries):
    words = {w for q in queries for w in _plain(q).split() if len(w) > 1} - _SKIP
    related = set().union(*(_ALIASES.get(w, set()) for w in words)) - words

    def score(value):
        # Split Lean's CamelCase module names as well as natural-language text.
        value = re.sub(r"([a-z])([A-Z])", r"\1 \2", value)
        terms = set(_plain(value).split())
        return 3 * len(words & terms) + len(related & terms)

    for label, url, context in entries:
        weight = 3 * score(label) + score(context)
        if weight:
            yield weight, label, url


def search_catalogues(queries, limit=10, get=_get):
    """Return separate lists of leads. Partial/failed downloads remain visible."""
    queries = list(queries)
    results = []
    for name, url, read in (
        ("OpenAI Math", OA + "/blob/main/CONTENTS.md", _openai),
        ("Anthropic Formal Math", ANT, _anthropic),
        ("Google DeepMind PaperLib", GOOGLE, _google),
    ):
        result = dict(name=name, url=url, queries=list(queries), hits=[],
                      checked=datetime.now(timezone.utc).isoformat())
        try:
            entries, revision, partial = read(get)
            if not entries:
                raise ValueError("Leerer Katalog oder neues Format")
            matches = sorted(_rank(entries, queries), key=lambda x: -x[0])
            result.update(status="partial" if partial else "ok", revision=revision,
                          examined=len(entries), matched=len(matches),
                          hits=[dict(title=t, url=u) for _, t, u in matches[:max(0, limit)]])
            if read is _openai:
                try:
                    history = get(RAW + "openai/math/main/history.md")
                    if not history.startswith("# History"):
                        raise ValueError("Format des Änderungsprotokolls prüfen")
                    result["history_sha256"] = sha256(history.encode()).hexdigest()
                    result["history_matches"] = [
                        line[:260] for _, line, _ in _rank(
                            [(line, HISTORY, "") for line in history.splitlines()], queries)
                    ][:max(0, limit)]
                except (OSError, HTTPException, ValueError) as exc:
                    result.update(status="partial", history_error=str(exc))
        except (OSError, HTTPException, ValueError, KeyError, TypeError, AttributeError) as exc:
            result.update(status="error", error=str(exc))
        results.append(result)
    return results


def as_markdown(results):
    yield "Kandidaten zur manuellen Prüfung, ohne Beweisbewertung"
    for r in results:
        prefix = "- [{}]({})".format(r["name"], r["url"])
        if r["status"] == "error":
            yield prefix + " · Abruf oder Auswertung fehlgeschlagen · " + r["error"]
            continue
        yield "{} · {} von {} · {} · {} · {}".format(
            prefix, r["matched"], r["examined"], r["status"], r["checked"], r["revision"])
        if "history_error" in r:
            yield "  - Änderungsprotokoll nicht verfügbar · " + r["history_error"]
        if "history_matches" in r:
            yield "  - Hinweise im Änderungsprotokoll (Auswahl) · " + str(len(r["history_matches"]))
        for hit in r["hits"]:
            title = re.sub(r"[\[\]<>]", "", hit["title"])
            yield "  - [{}]({})".format(title, hit["url"])
    yield "[Korrekturen und Rückzüge]({}) prüfen.".format(HISTORY)
