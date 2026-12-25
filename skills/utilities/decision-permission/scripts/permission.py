"""Einen Menschen per klickbarem Formular um Berechtigungen bitten und die Antwort genau einmal zustellen.

    python permission.py ask anfrage.json --session NAME    # Fenster oeffnen, warten, Antwort als JSON ausgeben
    python permission.py show ID --session NAME             # dieselbe Anfrage noch einmal zeigen
    python permission.py open --session NAME                # Antworten abholen, die noch niemand bekommen hat

Exit 0 = Antwort liegt vor (auch ein Nein), 2 = Anfrage oder Antwort ungueltig, 3 = noch keine Antwort.
Formular und Speicherdienst kommen aus decision-draw (Geschwisterordner). Format der Anfrage: SKILL.md.

Grenze: Die Antwort ist eine Datei. Ein anderes Programm desselben Nutzers koennte sie schreiben. Sie ersetzt keine
Sicherheitsregel, die ein Ja im Chat verlangt."""
import argparse
import datetime as dt
import json
import os
import re
import secrets
import sys
import time
from pathlib import Path

FORM = Path(__file__).resolve().parents[2] / "decision-draw" / "scripts" / "formular"
sys.path.insert(0, str(FORM))
import build_form  # noqa: E402
import serve_form  # noqa: E402

STORE = Path(os.environ.get("DECISION_PERMISSION_DIR") or Path.home() / ".decision-permission")
ID_RX = re.compile(r"erlaubnis-[0-9]{8}-[0-9]{6}-[0-9a-f]{8}")
MAX_HOURS = 72
# Art -> Grund der Markierung. Markierte Posten gibt es nur einzeln, nie fuer den ganzen Auftrag.
SENSITIVE = {"loeschen": "Löschen", "geld": "Geld", "veroeffentlichen": "Veröffentlichen", "senden": "Nachricht an andere",
             "rechte": "Zugriffsrechte oder Bedingungen"}
KINDS = {*SENSITIVE, "sonst"}
FIELDS = {"id", "titel", "was", "ziel", "umfang", "art", "kosten", "rueckgaengig", "folge_bei_nein"}
GRANT = {"A": "einmal", "B": "auftrag", "N": "nein", build_form.RQ: "rueckfrage", None: "offen"}


class Refused(Exception):
    """Diese Anfrage oder Antwort gilt nicht."""


def now():
    return dt.datetime.now(dt.timezone.utc)


def form_data(req, doc, until):
    """Anfrage -> Daten fuer build_form. Ohne Empfehlung, damit es keinen Knopf 'alles erlauben' gibt."""
    if not isinstance(req, dict) or set(req) - {"titel", "kontext", "auftrag", "gueltig_stunden", "posten"}:
        raise Refused("Anfrage: unbekannte Felder oder kein Objekt")
    if not isinstance(req.get("auftrag"), str) or not req["auftrag"].strip():
        raise Refused("Anfrage: auftrag fehlt")
    posts = []
    for p in req.get("posten") or []:
        if not isinstance(p, dict) or set(p) != FIELDS or not all(isinstance(v, str) and v.strip() for v in p.values()):
            raise Refused("Posten braucht genau diese Textfelder: " + ", ".join(sorted(FIELDS)))
        if p["art"] not in KINDS:
            raise Refused(f"Posten {p['id']}: art muss eine von {', '.join(sorted(KINDS))} sein")
        options = [{"id": "A", "label": "Einmal erlauben", "wirkung": "Gilt für genau diese eine Aktion."}]
        if p["art"] not in SENSITIVE:
            options.append({"id": "B", "label": "Für diesen Auftrag erlauben", "wirkung": "Gilt auch für Wiederholungen im selben Auftrag, bis zur Frist."})
        options.append({"id": "N", "label": "Nein", "wirkung": p["folge_bei_nein"]})
        post = {"kuerzel": p["id"], "titel": p["titel"], "kontext": p["was"], "frage": f"Erlauben? Ziel: {p['ziel']}. Umfang: {p['umfang']}.",
                "optionen": options, "kosten_aufwand": p["kosten"], "risiko_rueckgaengig": p["rueckgaengig"],
                "frist": f"Die Erlaubnis gilt bis {until.astimezone():%d.%m.%Y, %H:%M} Uhr.", "folge_bei_nein": p["folge_bei_nein"]}
        if p["art"] in SENSITIVE:
            post |= {"sensitiv": True, "sensitiv_grund": SENSITIVE[p["art"]]}
        posts.append(post)
    return {"schema": build_form.DATA_SCHEMA, "dokument_id": doc, "titel": req.get("titel"), "kontext_kurz": req.get("kontext"),
            "buendel": [{"id": "erlaubnis", "titel": req["auftrag"], "posten": posts}]}


def create(req, session):
    """Formular und Anfrage in einen eigenen Ordner schreiben. Liefert die ID."""
    hours = req.get("gueltig_stunden", 24) if isinstance(req, dict) else 0
    if isinstance(hours, bool) or not isinstance(hours, (int, float)) or not 0 < hours <= MAX_HOURS:
        raise Refused(f"gueltig_stunden muss zwischen 0 und {MAX_HOURS} liegen")
    until = now() + dt.timedelta(hours=hours)
    doc = f"erlaubnis-{now():%Y%m%d-%H%M%S}-{secrets.token_hex(4)}"
    page, sha, items = build_form.build(form_data(req, doc, until))
    folder = STORE / doc
    folder.mkdir(parents=True)
    (folder / "formular.html").write_text(page, encoding="utf-8", newline="\n")
    meta = {"id": doc, "session": session, "auftrag": req["auftrag"], "gueltig_bis": until.isoformat(), "formular_sha256": sha, "items": items}
    (folder / "anfrage.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return doc


def load(doc, session):
    if not ID_RX.fullmatch(doc):
        raise Refused("ungültige ID")
    folder = STORE / doc
    try:
        meta = json.loads((folder / "anfrage.json").read_text(encoding="utf-8"))
    except OSError:
        raise Refused("diese Anfrage gibt es nicht") from None
    if meta["session"] != session:
        raise Refused("diese Anfrage gehört einer anderen Sitzung")
    if now() > dt.datetime.fromisoformat(meta["gueltig_bis"]):
        raise Refused("die Frist ist abgelaufen")
    embedded, actual = build_form.blank_hash((folder / "formular.html").read_text(encoding="utf-8"))
    if not embedded == actual == meta["formular_sha256"]:
        raise Refused("das Formular wurde verändert")
    return folder, meta


def collect(doc, session, settled=False):
    """Antwort pruefen und als zugestellt vermerken. None = noch keine Antwort, noch in der Korrekturfrist oder schon zugestellt.

    settled=True nur, wenn der Speicherdienst beendet ist und niemand mehr korrigieren kann."""
    folder, meta = load(doc, session)
    path = folder / f"{doc}.antwort.json"
    if not path.is_file():
        return None
    if not settled and time.time() - path.stat().st_mtime < serve_form.ONCE_GRACE:
        return None  # ein Nein kann noch nachkommen
    answer = json.loads(path.read_text(encoding="utf-8"))
    errors = build_form.validate_answers(answer, meta["items"], meta["formular_sha256"], doc)
    if errors:
        raise Refused("die Antwort passt nicht zum Formular: " + "; ".join(errors))
    try:
        (folder / "zugestellt").open("x").close()  # gelingt genau einmal, auch bei zwei Abholern
    except FileExistsError:
        return None
    return {"id": doc, "auftrag": meta["auftrag"], "gueltig_bis": meta["gueltig_bis"],
            "posten": [{"id": i["id"], "titel": i["theme"], "umfang": i["question"], "erlaubnis": GRANT[answer["answers"][i["id"]]["choice"]],
                        "anmerkung": answer["answers"][i["id"]]["note"]} for i in meta["items"]]}


def show(doc, session, open_browser=True):
    folder, _ = load(doc, session)
    if (folder / "zugestellt").exists():
        raise Refused("diese Anfrage ist schon beantwortet und zugestellt")
    print(f"Anfrage: {doc}", flush=True)
    serve_form.serve(folder / "formular.html", folder, once=serve_form.ONCE_GRACE, open_browser=open_browser)
    return collect(doc, session, settled=True)


def pending(session):
    """Alle abholbaren Antworten dieser Sitzung, dazu die IDs ohne Antwort und die mit ungueltiger Antwort. Fremde und
    abgelaufene Anfragen bleiben still liegen."""
    answers, waiting, invalid = [], [], []
    for folder in sorted(STORE.glob("erlaubnis-*")):
        if (folder / "zugestellt").exists():
            continue
        try:
            load(folder.name, session)
        except (Refused, ValueError, KeyError):
            continue
        try:
            got = collect(folder.name, session)
        except (Refused, ValueError) as exc:  # darf gueltige Antworten auf andere Anfragen nicht aufhalten
            invalid.append({"id": folder.name, "grund": str(exc)})
            continue
        if got:
            answers.append(got)
        elif not (folder / "zugestellt").exists():
            waiting.append(folder.name)
    return {"antworten": answers, "ohne_antwort": waiting, "ungueltig": invalid}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, arg in (("ask", "anfrage"), ("show", "id"), ("open", None)):
        s = sub.add_parser(name)
        if arg:
            s.add_argument(arg)
            s.add_argument("--no-open", action="store_true", help="Browser nicht starten, nur die Adresse ausgeben")
        s.add_argument("--session", required=True, help="eindeutiger Name der fragenden Sitzung")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "open":
            result = pending(a.session)
            found = bool(result["antworten"])
        else:
            doc = create(json.loads(Path(a.anfrage).read_text(encoding="utf-8")), a.session) if a.cmd == "ask" else a.id
            result = show(doc, a.session, not a.no_open)
            found = result is not None
    except (Refused, ValueError, build_form.FormError) as exc:
        print("UNGUELTIG:", "; ".join(getattr(exc, "errors", [])) or exc, file=sys.stderr)
        return 2
    print(json.dumps(result or {"id": doc, "erlaubnis": "keine Antwort"}, ensure_ascii=False, indent=1))
    return 0 if found else 3


if __name__ == "__main__":
    sys.exit(main())
