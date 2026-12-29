#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Umfassende Stdlib-Unit-Tests für kalender_core.py (v0.2.0)."""

from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import re
import sqlite3
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

import kalender_core as kc  # noqa: E402


class KalenderCoreV02Tests(unittest.TestCase):
    """Testet Migration, Multi-Silo-Profile, Sync/Import und alle Berichtsformate."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.store = self.tmp_path / "test_store.db"
        self._old_env = os.environ.get("KALENDER_STORE")
        os.environ.pop("KALENDER_STORE", None)

    def tearDown(self) -> None:
        if self._old_env is not None:
            os.environ["KALENDER_STORE"] = self._old_env
        else:
            os.environ.pop("KALENDER_STORE", None)
        self._tmp.cleanup()

    def _run_cli(self, *args: str) -> tuple[int, str, str]:
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
            rc = kc.main(["--store", str(self.store), *args])
        return rc, out_buf.getvalue(), err_buf.getvalue()

    def test_01_v01_legacy_store_additive_migration(self) -> None:
        """Bestehende v0.1-Stores (nur 11 events-Spalten) migrieren verlustfrei."""
        conn = sqlite3.connect(str(self.store))
        conn.execute(
            """
            CREATE TABLE events (
                id           TEXT PRIMARY KEY,
                title        TEXT NOT NULL,
                date         TEXT NOT NULL,
                time         TEXT,
                duration_min INTEGER,
                location     TEXT,
                description  TEXT,
                recurrence   TEXT,
                ics_uid      TEXT UNIQUE,
                created_at   TEXT NOT NULL,
                updated_at   TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """INSERT INTO events VALUES
               ('leg00001', 'Alttermin Zahnarzt', '2026-12-10', '09:00', 45,
                'Praxis Nord', 'Kontrolle', NULL, 'leg-1@kal', '2026-06-22T10:00:00', '2026-06-22T10:00:00')"""
        )
        conn.commit()
        conn.close()

        events = kc.list_events(self.store)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["id"], "leg00001")
        self.assertEqual(events[0]["calendar_id"], "user")
        self.assertEqual(events[0]["status"], "planned")
        self.assertEqual(events[0]["end_time"], "09:45")

        conn = sqlite3.connect(str(self.store))
        cols = {row[1] for row in conn.execute("PRAGMA table_info(events)").fetchall()}
        conn.close()
        for expected_col in (
            "calendar_id",
            "category",
            "source_calendar_id",
            "source_event_id",
            "link_mode",
            "external_id",
            "end_time",
            "status",
        ):
            self.assertIn(expected_col, cols)

    def test_02_default_silos_seeded_and_profile_crud(self) -> None:
        """Alle 8 Standard-Silos sind vorhanden; eigene Silos anlegbar; 'user' geschützt."""
        cals = kc.list_calendars(self.store)
        ids = {c["id"] for c in cals}
        self.assertEqual(
            ids,
            {
                "user",
                "tickets",
                "finanzen",
                "gesundheit",
                "geburtstage_privat",
                "geburtstage_beruflich",
                "terminpilot",
                "routinen",
            },
        )
        created = kc.add_calendar(
            self.store,
            "verein_2027",
            "Vereinskalender",
            category="community",
            color="#0ea5e9",
            description="Sitzungen",
        )
        self.assertEqual(created["id"], "verein_2027")
        self.assertEqual(len(kc.list_calendars(self.store)), 9)

        with self.assertRaises(ValueError):
            kc.delete_calendar(self.store, "user")

        rc, _out, err = self._run_cli("calendar", "delete", "user")
        self.assertEqual(rc, 1)
        self.assertIn("user", err)

        self.assertTrue(kc.delete_calendar(self.store, "verein_2027"))
        self.assertFalse(kc.delete_calendar(self.store, "verein_2027"))

    def test_03_silo_filtering_merged_single_and_comma_list(self) -> None:
        """Prüft --calendar all, Einzel-Silo, Kommaliste, --category und --search."""
        kc.add_event(self.store, "Privates Abendessen", "2027-02-10", "19:00", 90, calendar_id="user")
        kc.add_event(self.store, "Hautarzt Screening", "2027-02-11", "08:30", 30, calendar_id="gesundheit")
        kc.add_event(self.store, "Umsatzsteuer-Voranmeldung", "2027-02-12", "11:00", 60, calendar_id="finanzen")
        kc.add_event(self.store, "Ticket-Review Block", "2027-02-13", "14:00", 60, calendar_id="tickets")

        all_evs = kc.get_events_by_date_range(self.store, "2027-02-01", "2027-02-28", calendar="all")
        self.assertEqual(len(all_evs), 4)

        health_evs = kc.get_events_by_date_range(self.store, "2027-02-01", "2027-02-28", calendar="gesundheit")
        self.assertEqual([e["title"] for e in health_evs], ["Hautarzt Screening"])

        combo_evs = kc.get_events_by_date_range(self.store, "2027-02-01", "2027-02-28", calendar="user,finanzen")
        self.assertEqual(len(combo_evs), 2)
        self.assertEqual({e["calendar_id"] for e in combo_evs}, {"user", "finanzen"})

        cat_evs = kc.list_events(self.store, category="health")
        self.assertEqual(len(cat_evs), 1)
        self.assertEqual(cat_evs[0]["calendar_id"], "gesundheit")

        search_evs = kc.list_events(self.store, search="umsatzsteuer")
        self.assertEqual(len(search_evs), 1)
        self.assertEqual(search_evs[0]["calendar_id"], "finanzen")

    def test_04_cli_time_queries_day_week_month_year_range_json(self) -> None:
        """Prüft CLI-Abfragen today, day, week, month, year, range und list mit --json."""
        today_str = date.today().isoformat()
        kc.add_event(self.store, "Heute-Check", today_str, "10:00", 30, calendar_id="user")
        kc.add_event(self.store, "Augenarzt 2027", "2027-05-19", "15:00", 45, calendar_id="gesundheit")
        kc.add_event(self.store, "Zahnreinigung 2027", "2027-11-04", "09:00", 60, calendar_id="gesundheit")

        rc, out, _ = self._run_cli("today", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["count"], 1)

        rc, out, _ = self._run_cli("day", "--date", "2027-05-19", "--calendar", "gesundheit", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["events"][0]["title"], "Augenarzt 2027")

        rc, out, _ = self._run_cli("week", "--from", "2027-05-17", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["count"], 1)

        rc, out, _ = self._run_cli("month", "--month", "2027-05", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["count"], 1)

        rc, out, _ = self._run_cli("year", "--year", "2027", "--calendar", "gesundheit", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["count"], 2)

        rc, out, _ = self._run_cli("range", "--from", "2027-05-01", "--to", "2027-12-01", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["count"], 2)

    def test_05_mirror_idempotency_and_sync_mirrors_lifecycle(self) -> None:
        """mirror aktualisiert idempotent; sync-mirrors erkennt updated, unchanged und orphaned."""
        src_id = kc.add_event(
            self.store,
            "Projekt-Workshop",
            "2026-12-14",
            "13:00",
            120,
            location="Raum 2",
            calendar_id="terminpilot",
        )
        m1 = kc.mirror_event(self.store, src_id, "user")
        self.assertEqual(m1["action"], "created")
        mirror_id = m1["id"]

        # Zweiter mirror-Aufruf legt kein Duplikat an
        m2 = kc.mirror_event(self.store, src_id, "user")
        self.assertEqual(m2["action"], "updated")
        self.assertEqual(m2["id"], mirror_id)
        self.assertEqual(len(kc.list_events(self.store, calendar="user")), 1)

        # Unveränderter Sync
        sync1 = kc.sync_mirrors(self.store)
        self.assertEqual((sync1["updated"], sync1["unchanged"], sync1["orphaned"]), (0, 1, 0))

        # Quelltermin ändern -> sync-mirrors übernimmt Änderung
        conn = sqlite3.connect(str(self.store))
        conn.execute("UPDATE events SET title = 'Projekt-Workshop (verschoben)', time = '15:00' WHERE id = ?", (src_id,))
        conn.commit()
        conn.close()

        sync2 = kc.sync_mirrors(self.store)
        self.assertEqual((sync2["updated"], sync2["unchanged"], sync2["orphaned"]), (1, 0, 0))
        mirrored = kc.list_events(self.store, calendar="user")[0]
        self.assertEqual(mirrored["title"], "Projekt-Workshop (verschoben)")
        self.assertEqual(mirrored["time"], "15:00")

        # Quelltermin löschen -> Spiegel wird als orphaned gemeldet
        kc.delete_event(self.store, src_id)
        sync3 = kc.sync_mirrors(self.store)
        self.assertEqual((sync3["updated"], sync3["unchanged"], sync3["orphaned"]), (0, 0, 1))

    def test_06_transfer_and_clone_semantics(self) -> None:
        """transfer verschiebt mit Herkunftsnachweis; clone erstellt unabhängige Kopie."""
        ev_id = kc.add_event(self.store, "Steuerberatung", "2027-01-20", "10:00", 60, calendar_id="user")
        tr = kc.transfer_event(self.store, ev_id, "finanzen")
        self.assertEqual(tr["action"], "transferred")
        self.assertEqual(tr["source_calendar_id"], "user")
        self.assertEqual(len(kc.list_events(self.store, calendar="user")), 0)
        moved = kc.list_events(self.store, calendar="finanzen")[0]
        self.assertEqual(moved["link_mode"], "transfer")
        self.assertEqual(moved["source_calendar_id"], "user")

        cl = kc.clone_event(self.store, ev_id, "routinen")
        self.assertEqual(cl["action"], "cloned")
        self.assertNotEqual(cl["id"], ev_id)
        cloned = kc.list_events(self.store, calendar="routinen")[0]
        self.assertEqual(cloned["link_mode"], "clone")
        self.assertNotEqual(cloned["ics_uid"], moved["ics_uid"])

    def test_07_terminpilot_ics_import_unfolding_and_idempotency(self) -> None:
        """RFC-5545-Import inkl. Line-Unfolding, TZID, DURATION, Ganztagstermin & Idempotenz."""
        ics_file = self.tmp_path / "terminpilot.ics"
        ics_text = (
            "BEGIN:VCALENDAR\r\n"
            "VERSION:2.0\r\n"
            "PRODID:-//TerminPilot//Poll//DE\r\n"
            "BEGIN:VEVENT\r\n"
            "UID:tp-vote-101@terminpilot.example\r\n"
            "SUMMARY:Beirats\r\n"
            " sitzung\\, Quartal 4\r\n"
            "DTSTART;TZID=Europe/Berlin:20261215T160000\r\n"
            "DTEND;TZID=Europe/Berlin:20261215T173000\r\n"
            "LOCATION:Konferenzraum Süd\r\n"
            "DESCRIPTION:Abgestimmter Termin\\nTeilnehmer: 6\r\n"
            "CATEGORIES:coordination\r\n"
            "END:VEVENT\r\n"
            "BEGIN:VEVENT\r\n"
            "UID:tp-holiday-102@terminpilot.example\r\n"
            "SUMMARY:Klausurtag\r\n"
            "DTSTART;VALUE=DATE:20261218\r\n"
            "RRULE:FREQ=YEARLY\r\n"
            "END:VEVENT\r\n"
            "END:VCALENDAR\r\n"
        )
        ics_file.write_text(ics_text, encoding="utf-8")

        res1 = kc.import_ics(self.store, ics_file, calendar_id="terminpilot")
        self.assertEqual((res1["imported"], res1["updated"], res1["unchanged"]), (2, 0, 0))

        tp_events = kc.list_events(self.store, calendar="terminpilot")
        self.assertEqual(len(tp_events), 2)
        first = tp_events[0]
        self.assertEqual(first["title"], "Beiratssitzung, Quartal 4")
        self.assertEqual(first["date"], "2026-12-15")
        self.assertEqual(first["time"], "16:00")
        self.assertEqual(first["end_time"], "17:30")
        self.assertEqual(first["duration_min"], 90)
        self.assertIn("Teilnehmer: 6", first["description"])

        # Zweiter Import derselben Datei ist 100 % idempotent
        res2 = kc.import_ics(self.store, ics_file, calendar_id="terminpilot")
        self.assertEqual((res2["imported"], res2["updated"], res2["unchanged"]), (0, 0, 2))
        self.assertEqual(len(kc.list_events(self.store, calendar="terminpilot")), 2)

        # Aktualisierte Uhrzeit in ICS -> updated=1, unchanged=1
        ics_file.write_text(ics_text.replace("20261215T160000", "20261215T163000"), encoding="utf-8")
        res3 = kc.import_ics(self.store, ics_file, calendar_id="terminpilot")
        self.assertEqual((res3["imported"], res3["updated"], res3["unchanged"]), (0, 1, 1))

        # Import derselben Datei in ein zweites Silo funktioniert kollisionsfrei
        res_other = kc.import_ics(self.store, ics_file, calendar_id="user")
        self.assertEqual(res_other["imported"], 2)

    def test_08_ics_export_filtered_and_roundtrip(self) -> None:
        """ICS-Export schreibt CATEGORIES:<calendar_id> und lässt sich sauber re-importieren."""
        kc.add_event(self.store, "Kardiologie", "2027-04-08", "11:15", 45, calendar_id="gesundheit")
        kc.add_event(self.store, "Steuerfrist", "2027-04-10", "09:00", 30, calendar_id="finanzen")

        ics_out = kc.export_ics(self.store, calendar="gesundheit", from_date="2027-04-01", to_date="2027-04-30")
        self.assertIn("SUMMARY:Kardiologie", ics_out)
        self.assertIn("CATEGORIES:gesundheit,health", ics_out)
        self.assertNotIn("Steuerfrist", ics_out)

        fresh_store = self.tmp_path / "roundtrip.db"
        imp = kc.import_ics(fresh_store, ics_out, calendar_id="gesundheit", raw_text=True)
        self.assertEqual(imp["imported"], 1)

    def test_08b_status_is_separate_from_delete_and_filterable(self) -> None:
        """done/undone/status ändern nur den Status; --status filtert die Abfragen."""
        ids = {
            title: kc.add_event(self.store, title, "2027-05-03", "10:00", 30)
            for title in ("Offen", "Fertig", "Abgesagt", "Vielleicht")
        }
        self.assertEqual(kc.mark_event_done(self.store, ids["Fertig"])["old_status"], "planned")
        kc.set_event_status(self.store, ids["Abgesagt"], "cancelled")
        kc.set_event_status(self.store, ids["Vielleicht"], "tentative")

        def titles(status: str) -> set[str]:
            return {ev["title"] for ev in kc.list_events(self.store, status=status)}

        self.assertEqual(titles("all"), set(ids))
        self.assertEqual(titles("open"), {"Offen", "Vielleicht"})
        self.assertEqual(titles("done"), {"Fertig"})
        self.assertEqual(titles("cancelled"), {"Abgesagt"})

        kc.mark_event_undone(self.store, ids["Fertig"])
        self.assertEqual(titles("done"), set())
        with self.assertRaises(ValueError):
            kc.set_event_status(self.store, ids["Offen"], "weg")
        with self.assertRaises(ValueError):
            kc.mark_event_done(self.store, "gibt-es-nicht")
        with self.assertRaises(ValueError):
            kc.list_events(self.store, status="weg")

    def test_08c_ics_status_is_valid_and_survives_roundtrip(self) -> None:
        """VEVENT kennt kein COMPLETED; der Status bleibt beim Wiedereinlesen trotzdem erhalten."""
        wanted = {"A": "planned", "B": "done", "C": "cancelled", "D": "tentative"}
        for title, status in wanted.items():
            event_id = kc.add_event(self.store, title, "2027-05-04", "10:00", 30)
            kc.set_event_status(self.store, event_id, status)

        ics_out = kc.export_ics(self.store, calendar="all")
        exported = {line[7:] for line in ics_out.splitlines() if line.startswith("STATUS:")}
        self.assertEqual(exported, {"CONFIRMED", "CANCELLED", "TENTATIVE"})

        fresh_store = self.tmp_path / "status.db"
        kc.import_ics(fresh_store, ics_out, calendar_id="user", raw_text=True)
        got = {ev["title"]: ev["status"] for ev in kc.list_events(fresh_store)}
        self.assertEqual(got, wanted)

        foreign = ics_out.replace("STATUS:CONFIRMED\r\nX-KALENDER-STATUS:DONE", "STATUS:COMPLETED")
        self.assertIn("STATUS:COMPLETED", foreign)
        self.assertEqual(
            {ev["title"]: ev["status"] for ev in kc.parse_ics_events(foreign)}["B"], "done"
        )

    def _ics(self, status_lines: str) -> str:
        return (
            "BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nUID:extern-1\r\nSUMMARY:Extern\r\n"
            f"DTSTART:20270505T100000\r\n{status_lines}END:VEVENT\r\nEND:VCALENDAR\r\n"
        )

    def _import_status(self, status_lines: str) -> tuple[dict, str]:
        res = kc.import_ics(self.store, self._ics(status_lines), calendar_id="terminpilot", raw_text=True)
        (ev,) = kc.list_events(self.store, calendar="terminpilot")
        return res, ev["status"]

    def test_08d_reimport_keeps_local_done_unless_source_cancels(self) -> None:
        """Ein lokales done überlebt den erneuten Import, eine Absage der Quelle gewinnt."""
        for status_lines in ("", "STATUS:CONFIRMED\r\n", "STATUS:TENTATIVE\r\n"):
            with self.subTest(status_lines=status_lines):
                self._import_status(status_lines)
                (ev,) = kc.list_events(self.store, calendar="terminpilot")
                kc.mark_event_done(self.store, ev["id"])
                res, status = self._import_status(status_lines)
                self.assertEqual((status, res["unchanged"], res["updated"]), ("done", 1, 0))
        self.assertEqual(self._import_status("STATUS:CANCELLED\r\n")[1], "cancelled")
        self.assertEqual(self._import_status("STATUS:CONFIRMED\r\n")[1], "planned")

    def test_08e_extra_ics_property_never_overrides_the_source(self) -> None:
        """Die X-Zeile ergänzt nur CONFIRMED; eine Absage oder ein fremder Wert bleibt unberührt."""
        cases = {
            "STATUS:CANCELLED\r\nX-KALENDER-STATUS:DONE\r\n": "cancelled",
            "STATUS:CANCELLED\r\nX-KALENDER-STATUS:QUATSCH\r\n": "cancelled",
            "STATUS:CONFIRMED\r\nX-KALENDER-STATUS:QUATSCH\r\n": "planned",
            "X-KALENDER-STATUS:DONE\r\n": "done",
        }
        for status_lines, wanted in cases.items():
            with self.subTest(status_lines=status_lines):
                (ev,) = kc.parse_ics_events(self._ics(status_lines))
                self.assertEqual(ev["status"], wanted)

    def test_08f_status_applies_to_source_and_mirrors(self) -> None:
        """Quelle und Spiegel tragen denselben Status, egal wo er gesetzt wird."""
        src = kc.add_event(self.store, "Vorsorge", "2027-05-06", "09:00", 30, calendar_id="gesundheit")
        other = kc.add_event(self.store, "Anderes", "2027-05-06", "11:00", 30, calendar_id="gesundheit")
        mirror = kc.mirror_event(self.store, src, "user")["id"]

        def statuses() -> dict[str, str]:
            return {ev["id"]: ev["status"] for ev in kc.list_events(self.store)}

        self.assertEqual(kc.mark_event_done(self.store, mirror)["linked_ids"], [src])
        kc.sync_mirrors(self.store)
        self.assertEqual(statuses(), {src: "done", mirror: "done", other: "planned"})
        self.assertEqual(kc.mark_event_undone(self.store, src)["linked_ids"], [mirror])
        self.assertEqual(statuses(), {src: "planned", mirror: "planned", other: "planned"})

        kc.delete_event(self.store, src)
        self.assertEqual(kc.mark_event_done(self.store, mirror)["linked_ids"], [])

    def test_preview_status_commands_do_not_even_migrate_the_store(self) -> None:
        src = kc.add_event(self.store, "Test", "2027-05-05", calendar_id="user")
        mirror = kc.mirror_event(self.store, src, "gesundheit")["id"]
        for command, args, before, expected in (
            ("done", (), "planned", "done"),
            ("undone", (), "done", "planned"),
            ("reopen", (), "done", "planned"),
            ("status", ("tentative",), "done", "tentative"),
            ("status", ("cancelled",), "planned", "cancelled"),
        ):
            with self.subTest(command=command, status=expected):
                kc.set_event_status(self.store, src, before)
                data = self.store.read_bytes()
                rc, out, err = self._run_cli(command, mirror, *args, "--dry-run", "--json")
                self.assertEqual(rc, 0, err)
                self.assertTrue(self.store.read_bytes() == data, "Vorschau hat den Kalender verändert")
                result = json.loads(out)
                self.assertTrue(result["dry_run"])
                self.assertEqual((result["id"], result["status"]), (mirror, expected))
                rc, out, err = self._run_cli("--dry-run", command, src, *args)
                self.assertEqual(rc, 0, err)
                self.assertIn("[DRY-RUN]", out)
                self.assertTrue(self.store.read_bytes() == data, "Textvorschau hat den Kalender verändert")
                rc, out, err = self._run_cli(command, mirror, *args, "--json")
                self.assertEqual(rc, 0, err)
                self.assertEqual(json.loads(out)["linked_ids"], [src])
                self.assertEqual({e["status"] for e in kc.list_events(self.store)}, {expected})

    def test_preview_status_never_creates_a_store(self) -> None:
        self.store = self.tmp_path / "noch nicht angelegt" / "termine.db"
        rc, out, err = self._run_cli("done", "unbekannt", "--dry-run", "--json")
        self.assertEqual(rc, 0, err)
        self.assertTrue(json.loads(out)["dry_run"])
        for args in (("done",), ("status", "id"), ("status", "id", "invalid"), ("done", "id", "--repair")):
            with self.subTest(args=args):
                self.assertNotEqual(self._run_cli(*args, "--dry-run")[0], 0)
        self.assertFalse(self.store.parent.exists())

    def test_preview_rejects_unsupported_writes(self) -> None:
        path = self.tmp_path / "test.ics"
        path.write_text(self._ics("STATUS:CANCELLED\r\n"), encoding="utf-8")
        for args in (
            ("import-ics", str(path)), ("mirror", "id", "--to", "user"),
            ("transfer", "id", "--to", "user"), ("clone", "id", "--to", "user"),
            ("calendar", "add", "ident", "--name", "Test"), ("calendar", "delete", "user"),
            ("sync-mirrors",), ("report", "--out", str(self.tmp_path / "test.html")),
        ):
            with self.subTest(args=args):
                rc, _, err = self._run_cli(*args, "--dry-run")
                self.assertNotEqual(rc, 0)
                self.assertIn("--dry-run", err)
                self.assertFalse(self.store.exists())
        self.assertFalse((self.tmp_path / "test.html").exists())

    def _family(self) -> tuple[str, str, str, str]:
        result, _ = self._import_status("STATUS:CONFIRMED\r\n")
        source = result["event_ids"][0]
        mirror = kc.mirror_event(self.store, source, "user")["id"]
        sibling = kc.mirror_event(self.store, mirror, "gesundheit")["id"]
        clone = kc.clone_event(self.store, source, "routinen")["id"]
        return source, mirror, sibling, clone

    def _import_at(self, event_id: str, lines: str) -> dict:
        event = next(e for e in kc.list_events(self.store) if e["id"] == event_id)
        text = self._ics(lines).replace("UID:extern-1", "UID:" + event["ics_uid"])
        return kc.import_ics(self.store, text, calendar_id=event["calendar_id"], raw_text=True)

    def test_ics_status_updates_the_whole_family_before_sync(self) -> None:
        source, mirror, sibling, clone = self._family()
        for target in (mirror, source):
            for lines, expected in (
                ("STATUS:TENTATIVE\r\n", "tentative"),
                ("STATUS:CONFIRMED\r\nX-KALENDER-STATUS:DONE\r\n", "done"),
                ("STATUS:CANCELLED\r\nX-KALENDER-STATUS:DONE\r\n", "cancelled"),
                ("STATUS:CONFIRMED\r\n", "planned"),
            ):
                with self.subTest(target=target, status=expected):
                    res = self._import_at(target, lines)
                    self.assertEqual((res["updated"], res["event_ids"]), (1, [target]))
                    wanted = {source: expected, mirror: expected, sibling: expected, clone: "planned"}
                    self.assertEqual({e["id"]: e["status"] for e in kc.list_events(self.store)}, wanted)
                    self.assertEqual(self._import_at(target, lines)["unchanged"], 1)
                    self.assertEqual(kc.sync_mirrors(self.store)["updated"], 0)
                    self.assertEqual({e["id"]: e["status"] for e in kc.list_events(self.store)}, wanted)

    def test_ics_repairs_old_disagreement_even_when_the_imported_row_matches(self) -> None:
        source, mirror, sibling, clone = self._family()
        # Früher blieb die Erledigung auf das Original beschränkt.
        with contextlib.closing(sqlite3.connect(self.store)) as conn, conn:
            conn.execute("UPDATE events SET status = 'done' WHERE id = ?", (source,))
        self.assertEqual(self._import_at(mirror, "STATUS:CONFIRMED\r\n")["updated"], 1)
        done = {source: "done", mirror: "done", sibling: "done", clone: "planned"}
        self.assertEqual({e["id"]: e["status"] for e in kc.list_events(self.store)}, done)
        self.assertEqual(self._import_at(sibling, "STATUS:TENTATIVE\r\n")["unchanged"], 1)
        self.assertEqual(self._import_at(mirror, "STATUS:CANCELLED\r\n")["updated"], 1)
        with contextlib.closing(sqlite3.connect(self.store)) as conn, conn:
            conn.execute("UPDATE events SET status = 'planned' WHERE id = ?", (sibling,))
        self.assertEqual(self._import_at(source, "STATUS:CANCELLED\r\n")["updated"], 1)
        self.assertEqual(kc.sync_mirrors(self.store)["updated"], 0)

    def test_mirror_keeps_its_external_uid_after_own_ics_roundtrip(self) -> None:
        source, mirror, sibling, clone = self._family()
        self.assertEqual(self._import_at(mirror, "STATUS:TENTATIVE\r\n")["updated"], 1)
        res = kc.import_ics(self.store, self._ics("STATUS:CANCELLED\r\n"), calendar_id="user", raw_text=True)
        self.assertEqual((res["updated"], res["imported"], res["event_ids"]), (1, 0, [mirror]))
        wanted = {source: "cancelled", mirror: "cancelled", sibling: "cancelled", clone: "planned"}
        self.assertEqual({e["id"]: e["status"] for e in kc.list_events(self.store)}, wanted)
        self.assertEqual(kc.sync_mirrors(self.store)["updated"], 0)

    def _old_mirror(self) -> tuple[str, str, str, str]:
        source, mirror, sibling, clone = self._family()
        # 0.3.2 überschrieb beim Import der eigenen Spiegeldatei die externe UID.
        with contextlib.closing(sqlite3.connect(self.store)) as conn, conn:
            conn.execute("UPDATE events SET external_id = ics_uid WHERE id = ?", (mirror,))
        return source, mirror, sibling, clone

    def test_import_recovers_a_mirror_uid_overwritten_by_032(self) -> None:
        source, mirror, sibling, clone = self._old_mirror()
        raw = self._ics("STATUS:CANCELLED\r\n")
        res = kc.import_ics(self.store, raw, calendar_id="user", raw_text=True)
        self.assertEqual((res["updated"], res["imported"], res["event_ids"]), (1, 0, [mirror]))
        self.assertEqual(kc.import_ics(self.store, raw, calendar_id="user", raw_text=True)["unchanged"], 1)
        self.assertEqual(kc.sync_mirrors(self.store)["updated"], 0)
        events = {e["id"]: e for e in kc.list_events(self.store)}
        self.assertEqual(events[mirror]["external_id"], "extern-1")
        self.assertNotEqual(events[mirror]["ics_uid"], "extern-1")
        self.assertEqual({key: e["status"] for key, e in events.items()},
                         {source: "cancelled", mirror: "cancelled", sibling: "cancelled", clone: "planned"})

    def test_repair_matching_status_is_idempotent(self) -> None:
        _, mirror, _, _ = self._old_mirror()
        raw = self._ics("STATUS:CONFIRMED\r\n")
        for changed in (1, 0):
            res = kc.import_ics(self.store, raw, calendar_id="user", raw_text=True)
            self.assertEqual((res["updated"], res["unchanged"], res["imported"]), (changed, 1 - changed, 0))
            self.assertEqual(res["event_ids"], [mirror])
        self.assertEqual(kc.list_events(self.store, calendar="user")[0]["external_id"], "extern-1")

    def test_duplicate_uid_in_target_calendar_is_ambiguous_and_rolls_back(self) -> None:
        source, mirror, _, _ = self._old_mirror()
        unrelated = kc.add_event(self.store, "Anderes", "2027-05-05", external_id="extern-1")
        before = kc.list_events(self.store)
        raw = self._ics("STATUS:CANCELLED\r\n")
        first = "BEGIN:VEVENT\r\nUID:new\r\nSUMMARY:Neu\r\nDTSTART:20270507T100000\r\nEND:VEVENT\r\n"
        with self.assertRaisesRegex(ValueError, "mehrdeutig"):
            kc.import_ics(self.store, raw.replace("BEGIN:VEVENT", first + "BEGIN:VEVENT"),
                          calendar_id="user", raw_text=True)
        self.assertEqual(kc.list_events(self.store), before)
        self.assertEqual(len({source, mirror, unrelated}), 3)

    def test_source_uid_does_not_identify_independent_copies_or_unrelated_calendars(self) -> None:
        self._old_mirror()
        raw = self._ics("STATUS:CANCELLED\r\n")
        for cal in ("routinen", "finanzen"):
            res = kc.import_ics(self.store, raw, calendar_id=cal, raw_text=True)
            self.assertEqual((res["imported"], res["updated"]), (1, 0))
        all_events = kc.list_events(self.store)
        self.assertEqual(len(all_events), 6)
        self.assertEqual(sum(e["status"] == "cancelled" for e in all_events), 2)

    def _old_cascade(self) -> tuple[str, str, str, str]:
        source, mirror, sibling, clone = self._old_mirror()
        # Eine weitere Spiegelung übernahm unter 0.3.2 die beschädigte Kennung.
        with contextlib.closing(sqlite3.connect(self.store)) as conn, conn:
            conn.execute("UPDATE events SET external_id = (SELECT ics_uid FROM events WHERE id = ?) "
                         "WHERE id = ?", (mirror, sibling))
        return source, mirror, sibling, clone

    def test_mirror_of_old_mirror_uses_original_identifier_on_create_and_refresh(self) -> None:
        source, mirror, sibling, _ = self._old_cascade()
        for calendar, action in (("tickets", "created"), ("gesundheit", "updated")):
            result = kc.mirror_event(self.store, mirror, calendar)
            self.assertEqual((result["action"], result["source_event_id"]), (action, source))
            if action == "updated":
                self.assertEqual(result["id"], sibling)
            event, = kc.list_events(self.store, calendar=calendar)
            self.assertEqual(event["external_id"], "extern-1")
            self.assertNotEqual(event["ics_uid"], "extern-1")

    def test_cascaded_mirror_matches_original_after_intermediate_repair(self) -> None:
        source, mirror, sibling, clone = self._old_cascade()
        kc.import_ics(self.store, self._ics("STATUS:CONFIRMED\r\n"), calendar_id="user", raw_text=True)
        self.assertEqual(kc.list_events(self.store, calendar="user")[0]["external_id"], "extern-1")
        raw = self._ics("STATUS:CANCELLED\r\n")
        for changed in (1, 0):
            res = kc.import_ics(self.store, raw, calendar_id="gesundheit", raw_text=True)
            self.assertEqual((res["updated"], res["unchanged"], res["imported"]), (changed, 1 - changed, 0))
            self.assertEqual(res["event_ids"], [sibling])
        self.assertEqual(kc.sync_mirrors(self.store)["updated"], 0)
        events = {e["id"]: e for e in kc.list_events(self.store)}
        self.assertEqual(events[sibling]["external_id"], "extern-1")
        self.assertEqual({key: e["status"] for key, e in events.items()},
                         {source: "cancelled", mirror: "cancelled", sibling: "cancelled", clone: "planned"})

    def test_cascaded_mirror_and_other_matching_entry_abort_import(self) -> None:
        self._old_cascade()
        kc.add_event(self.store, "Anderes", "2027-05-05", external_id="extern-1", calendar_id="gesundheit")
        before = kc.list_events(self.store)
        raw = self._ics("STATUS:CANCELLED\r\n")
        with self.assertRaisesRegex(ValueError, "mehrdeutig"):
            kc.import_ics(self.store, raw, calendar_id="gesundheit", raw_text=True)
        self.assertEqual(kc.list_events(self.store), before)

    def test_own_export_repairs_cascaded_mirror_without_replacing_its_uid(self) -> None:
        _, _, sibling, _ = self._old_cascade()
        uid = kc.list_events(self.store, calendar="gesundheit")[0]["ics_uid"]
        self.assertEqual(self._import_at(sibling, "STATUS:TENTATIVE\r\n")["event_ids"], [sibling])
        row, = kc.list_events(self.store, calendar="gesundheit")
        self.assertEqual((row["ics_uid"], row["external_id"]), (uid, "extern-1"))

    def test_intermediate_uid_does_not_bind_another_calendar_to_the_family(self) -> None:
        source, mirror, sibling, clone = self._old_cascade()
        uid = kc.list_events(self.store, calendar="user")[0]["ics_uid"]
        separate = kc.add_event(self.store, "Eigenständig", "2027-05-05", external_id=uid, calendar_id="gesundheit")
        raw = self._ics("STATUS:CANCELLED\r\n").replace("UID:extern-1", "UID:" + uid)
        res = kc.import_ics(self.store, raw, calendar_id="gesundheit", raw_text=True)
        self.assertEqual(res["event_ids"], [separate])
        self.assertEqual({e["id"]: e["status"] for e in kc.list_events(self.store)},
                         {source: "planned", mirror: "planned", sibling: "planned", clone: "planned", separate: "cancelled"})

    def test_import_of_original_export_preserves_distinct_external_identifier(self) -> None:
        source = kc.add_event(self.store, "Lokal", "2027-05-05", external_id="extern-1", calendar_id="tickets")
        mirror = kc.mirror_event(self.store, source, "user")["id"]
        uid = kc.list_events(self.store, calendar="tickets")[0]["ics_uid"]
        raw = self._ics("STATUS:CANCELLED\r\n").replace("UID:extern-1", "UID:" + uid)
        res = kc.import_ics(self.store, raw, calendar_id="user", raw_text=True)
        self.assertEqual((res["event_ids"], res["imported"]), ([mirror], 0))
        row, = kc.list_events(self.store, calendar="user")
        self.assertEqual((row["external_id"], row["status"]), ("extern-1", "cancelled"))

    def test_orphan_cannot_be_used_to_create_a_new_link(self) -> None:
        source, mirror, _, _ = self._family()
        kc.delete_event(self.store, source)
        before = kc.list_events(self.store)
        with self.assertRaisesRegex(ValueError, "Original"):
            kc.mirror_event(self.store, mirror, "tickets")
        self.assertEqual(kc.list_events(self.store), before)

    def test_mirror_of_moved_original_checks_both_current_calendars(self) -> None:
        source, mirror, _, _ = self._family()
        kc.transfer_event(self.store, source, "tickets")
        for cal in ("user", "tickets"):
            with self.assertRaisesRegex(ValueError, "Ziel-Kalender"):
                kc.mirror_event(self.store, mirror, cal)
        result = kc.mirror_event(self.store, mirror, "terminpilot")
        self.assertEqual((result["source_event_id"], result["source_calendar_id"]), (source, "tickets"))

    def test_ics_peer_failure_rolls_back_the_whole_update(self) -> None:
        source, mirror, _, _ = self._family()
        with contextlib.closing(sqlite3.connect(self.store)) as conn, conn:
            conn.execute(
                """CREATE TRIGGER refuse_update BEFORE UPDATE OF status ON events
                   WHEN OLD.calendar_id = 'gesundheit' BEGIN SELECT RAISE(ABORT, 'stop'); END"""
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self._import_at(mirror, "STATUS:CANCELLED\r\n")
        self.assertEqual({e["status"] for e in kc.list_events(self.store)}, {"planned"})
        self.assertIn(source, {e["id"] for e in kc.list_events(self.store)})

    def test_08g_old_foreign_status_values_are_migrated(self) -> None:
        """Vor 0.3.1 unverändert importierte Werte tauchen wieder in den Filtern auf."""
        old = {"completed": "done", "Confirmed": "planned", "needs-action": "planned", "CANCELLED": "cancelled"}
        ids = {raw: kc.add_event(self.store, raw, "2027-05-07") for raw in old}
        conn = sqlite3.connect(str(self.store))
        conn.executemany("UPDATE events SET status = ? WHERE id = ?", list(ids.items()))
        conn.commit()
        conn.close()
        got = {ev["title"]: ev["status"] for ev in kc.list_events(self.store)}
        self.assertEqual(got, old)
        self.assertEqual([ev["title"] for ev in kc.list_events(self.store, status="done")], ["completed"])

    def test_09_render_html_views_and_xss_escaping(self) -> None:
        """HTML-Kalenderblätter für month/week/day/year/range inkl. @media print & XSS-Schutz."""
        kc.add_event(
            self.store,
            "Zahnarzt <script>alert(1)</script>",
            "2026-12-15",
            "10:00",
            60,
            location="Praxis Mitte",
            calendar_id="gesundheit",
        )
        kc.add_event(
            self.store,
            "Jahresabschluss",
            "2026-12-28",
            "14:00",
            90,
            calendar_id="finanzen",
        )

        html_month = kc.render_report(self.store, view="month", fmt="html", month_str="2026-12")["content"]
        self.assertIn("@media print", html_month)
        self.assertIn('class="cal-grid"', html_month)
        self.assertIn("<th>Mo</th>", html_month)
        self.assertIn("<th>So</th>", html_month)
        self.assertIn("#dc2626", html_month)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_month)
        self.assertNotIn("<script>alert(1)</script>", html_month)

        for v_name, kwargs in (
            ("week", {"week_from": "2026-12-14"}),
            ("day", {"day_str": "2026-12-15"}),
            ("year", {"year_str": "2026"}),
            ("range", {"range_from": "2026-12-01", "range_to": "2026-12-31"}),
        ):
            rep = kc.render_report(self.store, view=v_name, fmt="html", **kwargs)
            expected_count = 1 if v_name in {"day", "week"} else 2
            self.assertEqual(rep["events_count"], expected_count)
            self.assertIn("<!DOCTYPE html>", rep["content"])

    def test_10_render_markdown_and_text_reports(self) -> None:
        """MD- und TXT-Berichte enthalten Silo-Legende, Monatsgitter und Terminzeilen."""
        kc.add_event(self.store, "Orthopädie", "2026-12-03", "08:30", 45, calendar_id="gesundheit")
        md_rep = kc.render_report(self.store, view="month", fmt="md", month_str="2026-12")["content"]
        self.assertIn("| Mo | Di | Mi | Do | Fr | Sa | So |", md_rep)
        self.assertIn("`gesundheit`", md_rep)
        self.assertIn("Orthopädie", md_rep)

        txt_rep = kc.render_report(self.store, view="month", fmt="txt", month_str="2026-12")["content"]
        self.assertIn("|  Mo  |  Di  |  Mi  |  Do  |  Fr  |  Sa  |  So  |", txt_rep)
        self.assertIn("[gesundheit] Orthopädie", txt_rep)

    def test_11_render_pdf_valid_pdf14_xref_and_umlauts(self) -> None:
        """PDF-Bericht erzeugt valides %PDF-1.4 mit korrekten xref-Offsets und WinAnsi-Umlauten."""
        kc.add_event(
            self.store,
            "Zahnärztliche Vorsorge für März & Größe",
            "2027-03-18",
            "09:15",
            45,
            location="Ärztehaus Südstraße",
            calendar_id="gesundheit",
        )
        pdf_month_path = self.tmp_path / "dez_2026.pdf"
        kc.add_event(self.store, "Weihnachtsplanung", "2026-12-20", "16:00", 60, calendar_id="user")
        rep_m = kc.render_report(
            self.store,
            view="month",
            fmt="pdf",
            month_str="2026-12",
            out_path=pdf_month_path,
        )
        self.assertTrue(pdf_month_path.is_file())
        self.assertGreater(rep_m["bytes"], 600)

        pdf_year_path = self.tmp_path / "arzt_2027.pdf"
        rc, out, _ = self._run_cli(
            "render",
            "--view",
            "year",
            "--year",
            "2027",
            "--calendar",
            "gesundheit",
            "--format",
            "pdf",
            "--title",
            "Arzttermine 2027 — Übersicht",
            "--out",
            str(pdf_year_path),
            "--json",
        )
        self.assertEqual(rc, 0)
        meta = json.loads(out)
        self.assertEqual(meta["events_count"], 1)

        raw_pdf = pdf_year_path.read_bytes()
        self.assertTrue(raw_pdf.startswith(b"%PDF-1.4\n"))
        self.assertTrue(raw_pdf.endswith(b"%%EOF\n"))
        self.assertIn(b"/WinAnsiEncoding", raw_pdf)
        # ä = \344, ü = \374, ß = \337 in WinAnsi octal literal
        self.assertIn(b"\\344", raw_pdf)
        self.assertIn(b"\\337", raw_pdf)

        # Prüfe exakte xref-Byte-Offsets gegen Objekt-Header
        xref_pos = raw_pdf.find(b"\nxref\n")
        self.assertGreater(xref_pos, 0)
        xref_lines = raw_pdf[xref_pos + 1 :].decode("ascii").splitlines()
        checked_objs = 0
        for line in xref_lines[2:]:
            if line.startswith("trailer"):
                break
            if line.strip().endswith(" f"):
                continue
            offset = int(line.split()[0])
            self.assertRegex(raw_pdf[offset : offset + 16].decode("ascii", errors="ignore"), r"^\d+ 0 obj")
            checked_objs += 1
        self.assertGreaterEqual(checked_objs, 6)

        # Ohne --out verweigert die CLI --format pdf sauber mit Exit 1
        rc_err, _o, err_s = self._run_cli("report", "--view", "month", "--format", "pdf")
        self.assertEqual(rc_err, 1)
        self.assertIn("--out", err_s)

    def test_pdf_names_characters_its_font_cannot_show(self) -> None:
        """Fremde Schriften erscheinen nicht unbemerkt als Fragezeichen."""
        kc.add_event(self.store, "Врач 医生", "2027-03-18", "09:15", 45, location="Łódź", calendar_id="gesundheit")
        args = ("report", "--view", "year", "--year", "2027", "--format", "pdf", "--out", str(self.tmp_path / "a.pdf"))
        rc, out, err = self._run_cli(*args)
        self.assertEqual(rc, 0)
        self.assertNotIn("Врач", out)
        for expected in ("В р а ч 医 生 Ł ź", "--format html"):
            self.assertIn(expected, err)
        rc, out, err = self._run_cli(*args, "--json")
        self.assertEqual([err.strip()], [f"[kalender] Hinweis: {w}" for w in json.loads(out)["warnings"]])
        rc, _out, err = self._run_cli(
            "report", "--view", "year", "--year", "2027", "--format", "html", "--out", str(self.tmp_path / "a.html")
        )
        self.assertEqual((rc, err), (0, ""))
        self.assertIn("Врач 医生", (self.tmp_path / "a.html").read_text(encoding="utf-8"))

    def test_pdf_shows_western_european_text_without_a_warning(self) -> None:
        """Auch zerlegt gespeicherte Umlaute und schmale Leerzeichen kommen richtig an."""
        title = "Šárka, Œuvre „Größe“ 5\u202f€ u\u0308ber 10\u201112 ✅"
        self.assertEqual(kc._pdf_missing_characters([title]), ["✅"])
        self.assertEqual(kc._pdf_missing_characters([title[:-1], "a\ufe0f\u200db\x07"]), [])
        self.assertEqual(
            kc._pdf_encode_str("Š Œ „ß“ 5\u202f€ u\u0308 10\u201112"), r"(\212 \214 \204\337\223 5 \200 \374 10-12)"
        )
        self.assertEqual(kc._pdf_encode_str("Çağrı Ł (a\\b)\n"), r"(\307agr? ? \(a\\b\) )")
        # Lieber ein sichtbares "?" als eine falsche Zahl oder ein umgekehrter Vergleich.
        self.assertEqual(
            kc._pdf_encode_str("1⅓ h, a ≠ b, x ≮ y, 10⁴, ⑫, 5ʰ, ﬁ, ５"), "(1? h, a ? b, x ? y, 10?, ?, 5?, fi, 5)"
        )

    def test_12_pdf_multipage_pagination(self) -> None:
        """Viele Termine im Jahresbericht umbrechen sauber auf mehrere PDF-Seiten."""
        for i in range(1, 66):
            day_num = ((i - 1) % 28) + 1
            month_num = ((i - 1) % 12) + 1
            kc.add_event(
                self.store,
                f"Kontrolltermin Nr. {i}",
                f"2027-{month_num:02d}-{day_num:02d}",
                "10:00",
                30,
                calendar_id="gesundheit",
            )
        out_pdf = self.tmp_path / "many.pdf"
        kc.render_report(self.store, view="year", fmt="pdf", year_str="2027", out_path=out_pdf)
        raw = out_pdf.read_bytes()
        m = re.search(rb"/Type /Pages /Kids \[[^\]]+\] /Count (\d+)", raw)
        self.assertIsNotNone(m)
        assert m is not None
        self.assertGreaterEqual(int(m.group(1)), 2)

    def test_13_render_ics_format_and_env_store_override(self) -> None:
        """report --format ics und Umgebungsvariable KALENDER_STORE funktionieren."""
        env_db = self.tmp_path / "env_cal.db"
        os.environ["KALENDER_STORE"] = str(env_db)
        out_buf = io.StringIO()
        with contextlib.redirect_stdout(out_buf):
            rc = kc.main(["add", "Env-Termin", "--date", "2027-07-07", "--calendar", "routinen", "--json"])
        self.assertEqual(rc, 0)
        self.assertTrue(env_db.is_file())

        rep_ics = kc.render_report(env_db, view="year", fmt="ics", year_str="2027", calendar="routinen")
        self.assertIn("BEGIN:VCALENDAR", rep_ics["content"])
        self.assertIn("SUMMARY:Env-Termin", rep_ics["content"])

    def test_14_cli_profile_and_silo_commands_end_to_end(self) -> None:
        """End-to-End-CLI-Durchlauf für calendar, mirror, sync-mirrors, transfer, clone, delete."""
        rc, out, _ = self._run_cli("calendar", "list", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["count"], 8)

        rc, out, _ = self._run_cli(
            "calendar", "add", "studium", "--name", "Studienkalender", "--category", "education", "--color", "#14b8a6", "--json"
        )
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["id"], "studium")

        rc, out, _ = self._run_cli(
            "add", "Klausur Mathematik", "--date", "2027-02-22", "--time", "09:00", "--duration", "120", "--calendar", "studium", "--json"
        )
        self.assertEqual(rc, 0)
        ev_id = json.loads(out)["id"]

        rc, out, _ = self._run_cli("mirror", ev_id, "--to", "user", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["action"], "created")

        rc, out, _ = self._run_cli("sync-mirrors", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["unchanged"], 1)

        rc, out, _ = self._run_cli("clone", ev_id, "--to", "tickets", "--json")
        self.assertEqual(rc, 0)
        clone_id = json.loads(out)["id"]

        rc, out, _ = self._run_cli("transfer", clone_id, "--to", "routinen", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["to_calendar_id"], "routinen")

        rc, out, _ = self._run_cli("delete", clone_id, "--json")
        self.assertEqual(rc, 0)
        self.assertTrue(json.loads(out)["deleted"])

        rc, out, _ = self._run_cli("check-backend", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["core_version"], "0.3.4")

    def test_15_stdlib_only_and_public_privacy_cleanliness(self) -> None:
        """Stellt sicher, dass keine Fremdpakete oder privaten Host-/Pfaddaten im Skill liegen."""
        allowed_stdlib = {
            "__future__", "ast", "calendar", "contextlib", "copy", "datetime", "html",
            "io", "json", "os", "pathlib", "re", "shutil", "sqlite3", "sys",
            "tempfile", "typing", "unicodedata", "unittest", "uuid", "kalender_core",
        }
        for py_path in SKILL_DIR.rglob("*.py"):
            tree = ast.parse(py_path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertIn(alias.name.split(".")[0], allowed_stdlib, py_path.name)
                elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                    self.assertIn(node.module.split(".")[0], allowed_stdlib, py_path.name)

        private_ip_re = re.compile(
            r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"
        )
        abs_user_path_re = re.compile(r"(?:[A-Za-z]:[\\/]+Users[\\/]+|/Users/[A-Za-z0-9_-]+/|/home/[A-Za-z0-9_-]+/)")
        for fpath in SKILL_DIR.rglob("*"):
            if fpath.is_file() and fpath.suffix in {".py", ".md"}:
                text = fpath.read_text(encoding="utf-8")
                self.assertIsNone(private_ip_re.search(text), f"Private IP in {fpath.name}")
                self.assertIsNone(abs_user_path_re.search(text), f"User path in {fpath.name}")

    def test_16_external_config_self_healing_and_custom_templates(self) -> None:
        """Prüft kalender-config.json, Selbstheilung (.corrupt.<ts>.bak) und eigene Templates."""
        import shutil

        cfg_root = self.tmp_path / "skill_cfg"
        cfg_root.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SKILL_DIR / "kalender-config.json", cfg_root / "kalender-config.json")
        shutil.copytree(SKILL_DIR / "templates", cfg_root / "templates")

        corrupt_override = cfg_root / "config.json"
        corrupt_override.write_text("{corrupt json", encoding="utf-8")

        loaded = kc.load_kalender_config(skill_root=cfg_root, repair=True)
        self.assertTrue(loaded["warnings"])
        self.assertTrue(loaded["healed"])
        self.assertTrue(list(cfg_root.glob("config.json.corrupt.*.bak")))
        self.assertEqual(loaded["config"]["defaults"]["calendar"], "user")

        custom_tpl_dir = cfg_root / "custom_tpl"
        custom_tpl_dir.mkdir(parents=True, exist_ok=True)
        (custom_tpl_dir / "agenda-report.template.md").write_text(
            "# CUSTOM {{title}}\n\n{{body_md}}\n",
            encoding="utf-8",
        )
        corrupt_override.write_text(
            json.dumps({"templates": {"custom_dir": "./custom_tpl"}}),
            encoding="utf-8",
        )
        kc.add_event(self.store, "Vorlagencheck", "2027-06-15", "10:00", 30, calendar_id="user")
        rep = kc.render_report(
            self.store,
            view="day",
            fmt="md",
            day_str="2027-06-15",
            skill_root=cfg_root,
        )
        self.assertTrue(rep["content"].startswith("# CUSTOM "))
        self.assertIn("Vorlagencheck", rep["content"])

        rc, out, _ = self._run_cli("check-config", "--json")
        self.assertEqual(rc, 0)
        parsed = json.loads(out)
        self.assertEqual(parsed["core_version"], "0.3.4")
        self.assertEqual(parsed["config"]["skill"], "kalender")


if __name__ == "__main__":
    unittest.main()
