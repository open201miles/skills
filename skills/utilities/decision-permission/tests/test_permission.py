import copy
import http.client
import json
import sys
import threading
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import permission as pm  # noqa: E402

ME = "agent-a"
ITEM = {"id": "P1", "titel": "Beitrag anlegen", "was": "Ich lege im Vereinsblog einen Entwurf an.", "ziel": "Vereinsblog", "umfang": "ein Entwurf",
        "art": "sonst", "kosten": "keine", "rueckgaengig": "Ja, der Entwurf lässt sich verwerfen.", "folge_bei_nein": "Der Text bleibt auf dem Rechner."}
REQUEST = {"titel": "Blog vorbereiten", "kontext": "Für den Vereinsblog brauche ich zwei Freigaben.", "auftrag": "Blogbeitrag Dezember",
           "posten": [ITEM, {**ITEM, "id": "P2", "titel": "Beitrag veröffentlichen", "art": "veroeffentlichen"}]}


@pytest.fixture(autouse=True)
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(pm, "STORE", tmp_path / "store")
    monkeypatch.setattr(pm.serve_form, "ONCE_GRACE", -1)  # Windows: Dateistempel kann knapp vor time.time() liegen
    return pm.STORE


def answer(doc, **choices):
    """Die Antwortdatei, wie das Formular sie schreibt."""
    meta = json.loads((pm.STORE / doc / "anfrage.json").read_text(encoding="utf-8"))
    out = {}
    for it in meta["items"]:
        c = choices.get(it["id"])
        out[it["id"]] = {"choice": c, "choice_label": {o["k"]: o["l"] for o in it["options"]}.get(c), "state": "answered" if c else "open", "note": "",
                         "via": "single" if c else None, "recommended": None, "avatar_prediction": None, "avatar_confidence": None, "marked": it["marked"]}
    n = sum(1 for c in choices.values() if c)
    return {"schema": pm.build_form.SCHEMA, "document_id": doc, "document_sha256": meta["formular_sha256"], "saved_at": "2026-01-01T10:00:00Z", "answers": out,
            "bulk_actions": {}, "gesamtabnahme": {"explicit": False, "at": None}, "counts": {"total": len(out), "answered": n, "questions": 0, "open": len(out) - n}}


def put(doc, obj):
    (pm.STORE / doc / f"{doc}.antwort.json").write_text(json.dumps(obj), encoding="utf-8")


def test_answer_is_delivered_exactly_once():
    doc = pm.create(REQUEST, ME)
    assert pm.pending(ME) == {"antworten": [], "ohne_antwort": [doc], "ungueltig": []}
    put(doc, answer(doc, P1="B", P2="N"))
    got = pm.pending(ME)["antworten"]
    assert [p["erlaubnis"] for p in got[0]["posten"]] == ["auftrag", "nein"]
    assert pm.pending(ME) == {"antworten": [], "ohne_antwort": [], "ungueltig": []}
    assert pm.collect(doc, ME) is None


def test_no_after_yes_is_not_lost(monkeypatch):
    """Solange der Nutzer korrigieren kann, bekommt niemand das erste Ja."""
    monkeypatch.setattr(pm.serve_form, "ONCE_GRACE", 60)
    doc = pm.create(REQUEST, ME)
    put(doc, answer(doc, P1="A", P2="A"))
    assert pm.pending(ME) == {"antworten": [], "ohne_antwort": [doc], "ungueltig": []}
    put(doc, answer(doc, P1="N", P2="N"))
    assert [p["erlaubnis"] for p in pm.collect(doc, ME, settled=True)["posten"]] == ["nein", "nein"]


def test_invalid_answer_does_not_block_the_others():
    bad, good = pm.create(REQUEST, ME), pm.create(REQUEST, ME)
    put(bad, {"schema": "x"})
    put(good, answer(good, P1="A"))
    got = pm.pending(ME)
    assert [a["id"] for a in got["antworten"]] == [good] and [i["id"] for i in got["ungueltig"]] == [bad]


def test_unanswered_item_is_never_a_yes():
    doc = pm.create(REQUEST, ME)
    put(doc, answer(doc, P1="A"))
    assert [p["erlaubnis"] for p in pm.collect(doc, ME)["posten"]] == ["einmal", "offen"]


def test_foreign_session_gets_nothing():
    doc = pm.create(REQUEST, ME)
    put(doc, answer(doc, P1="A", P2="A"))
    assert pm.pending("agent-b") == {"antworten": [], "ohne_antwort": [], "ungueltig": []}
    with pytest.raises(pm.Refused, match="anderen Sitzung"):
        pm.collect(doc, "agent-b")


def test_expired_answer_is_refused(monkeypatch):
    doc = pm.create({**REQUEST, "gueltig_stunden": 1}, ME)
    put(doc, answer(doc, P1="A", P2="A"))
    later = pm.now() + pm.dt.timedelta(hours=2)
    monkeypatch.setattr(pm, "now", lambda: later)
    with pytest.raises(pm.Refused, match="abgelaufen"):
        pm.collect(doc, ME)


def test_answer_or_form_that_does_not_match_is_refused():
    doc = pm.create(REQUEST, ME)
    other = answer(doc, P1="A", P2="A")
    other["document_sha256"] = "0" * 64
    put(doc, other)
    with pytest.raises(pm.Refused, match="passt nicht"):
        pm.collect(doc, ME)
    put(doc, answer(doc, P1="A", P2="A"))
    form = pm.STORE / doc / "formular.html"
    form.write_text(form.read_text(encoding="utf-8").replace("Vereinsblog", "Webshop"), encoding="utf-8")
    with pytest.raises(pm.Refused, match="verändert"):
        pm.collect(doc, ME)


def test_sensitive_item_cannot_be_allowed_for_the_whole_task():
    """Weder als Option im Formular noch ueber eine selbst geschriebene Antwort."""
    doc = pm.create({**REQUEST, "posten": [{**ITEM, "id": f"P{n}", "art": a} for n, a in enumerate(pm.SENSITIVE)]}, ME)
    meta = json.loads((pm.STORE / doc / "anfrage.json").read_text(encoding="utf-8"))
    assert all([o["k"] for o in it["options"]] == ["A", "N"] and it["marked"] for it in meta["items"])
    put(doc, answer(doc, P0="B"))
    with pytest.raises(pm.Refused):
        pm.collect(doc, ME)


def test_form_has_no_allow_all_and_no_preselection():
    page = (pm.STORE / pm.create(REQUEST, ME) / "formular.html").read_text(encoding="utf-8")
    body = page.split("<script")[0]
    assert "data-bulk=" not in body and "wie empfohlen</button>" not in body
    assert " checked" not in body


@pytest.mark.parametrize("change", [{"art": "egal"}, {"umfang": ""}, {"extra": "x"}])
def test_incomplete_request_is_refused(change):
    bad = copy.deepcopy(REQUEST)
    bad["posten"][0].update(change)
    with pytest.raises(pm.Refused):
        pm.create(bad, ME)
    with pytest.raises(pm.Refused):
        pm.create({**REQUEST, "gueltig_stunden": 1000}, ME)


def test_waiting_agent_gets_the_answer_after_submit(monkeypatch):
    """Der ganze Weg ohne Browser: Dienst laeuft, Antwort kommt per POST, der Aufruf kehrt mit der Antwort zurueck."""
    monkeypatch.setattr(pm.serve_form, "ONCE_GRACE", 0.3)
    servers, real = [], pm.serve_form.FormServer
    monkeypatch.setattr(pm.serve_form, "FormServer", lambda *a, **k: servers.append(real(*a, **k)) or servers[-1])
    doc = pm.create(REQUEST, ME)
    result = []
    t = threading.Thread(target=lambda: result.append(pm.show(doc, ME, open_browser=False)))
    t.start()
    end = time.monotonic() + 30
    while not servers and time.monotonic() < end:
        time.sleep(0.02)
    s = servers[0]
    time.sleep(1.2)
    assert t.is_alive(), "ohne Antwort wartet der Dienst weiter"
    c = http.client.HTTPConnection("127.0.0.1", s.port, timeout=5)
    c.request("POST", f"/{s.token}/save", json.dumps({"files": [{"name": f"{doc}.antwort.json", "text": json.dumps(answer(doc, P1="A", P2="N"))}]}),
              {"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{s.port}"})
    assert json.loads(c.getresponse().read())["agent_waits"] is True
    t.join(10)
    assert [p["erlaubnis"] for p in result[0]["posten"]] == ["einmal", "nein"]
