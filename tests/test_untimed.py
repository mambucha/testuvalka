"""Тест без таймера (налаштування timed: false, per-test).

Дедлайну немає: /current віддає seconds_left = None, питання не перевидається
й не обнуляється за часом – навіть якщо дедлайн видали ще до вимкнення
таймера. Захист доброчесності (вихід із вкладки -> нові числа) лишається.
"""

import sqlite3
import textwrap

from sqlalchemy import select

from app import models
from app.db import SessionLocal, engine as sa_engine, init_db
from app.load_tests import load_tests
from support import PAST, StudentClient, correct_answers, current_aq, set_current_deadline

UK = "untimedcheck"


def _load(tmp_path, timed_line=""):
    p = tmp_path / "t.yaml"
    p.write_text(textwrap.dedent(f"""
        - key: {UK}
          title: Без таймера
          question_count: 2
          bank: [linear_system_2x2, quadratic_roots]
          max_attempts: 1
          {timed_line}
        """), encoding="utf-8")
    load_tests(str(p))


def _timed():
    db = SessionLocal()
    try:
        return db.scalar(select(models.Test).where(models.Test.key == UK)).timed
    finally:
        db.close()


def test_loader_reads_timed_and_defaults_to_true(client, tmp_path):
    _load(tmp_path)
    assert _timed() is True
    _load(tmp_path, "timed: false")
    assert _timed() is False


def test_untimed_question_has_no_deadline_and_never_expires(client, tmp_path):
    _load(tmp_path, "timed: false")
    s = StudentClient(client)
    assert s.start(UK).status_code == 200
    c0 = s.current_json()
    assert c0["seconds_left"] is None
    assert current_aq(s.attempt_id).deadline_at is None

    # Навіть «прострочений» дедлайн (виданий до вимкнення таймера) не діє.
    set_current_deadline(s.attempt_id, PAST)
    c1 = s.current_json()
    assert c1["reissue"] == 0
    assert c1["question"]["statement"] == c0["question"]["statement"]
    assert c1["seconds_left"] is None

    # І відповідь після «дедлайну» оцінюється, а не відкидається як пізня.
    key = c0["question"]["key"]
    r = s.answer(correct_answers(key, test_key=UK)).json()
    assert r["ok"] is True and r["next"] is True


def test_untimed_still_reissues_on_leaving_the_tab(client, tmp_path):
    _load(tmp_path, "timed: false")
    s = StudentClient(client)
    s.start(UK)
    c0 = s.current_json()
    assert s.event("away", {"ms": 5000}).json()["reissued"] is True
    c1 = s.current_json()
    assert c1["reissue"] == 1
    assert c1["question"]["statement"] != c0["question"]["statement"]
    assert c1["seconds_left"] is None


def test_timed_test_unchanged(student):
    """Демо-тест (без поля timed) живе з таймером, як і раніше."""
    student.start()
    assert student.current_json()["seconds_left"] > 0


def test_migration_adds_timed_column_to_old_db(client):
    """Стара БД без колонки: _migrate додає її з True для наявних тестів."""
    db_path = sa_engine.url.database
    sa_engine.dispose()
    con = sqlite3.connect(db_path)
    try:
        con.execute("ALTER TABLE tests DROP COLUMN timed")
        con.commit()
        assert "timed" not in {r[1] for r in con.execute("PRAGMA table_info(tests)")}
    finally:
        con.close()
    init_db()
    con = sqlite3.connect(db_path)
    try:
        assert "timed" in {r[1] for r in con.execute("PRAGMA table_info(tests)")}
        assert {r[0] for r in con.execute("SELECT timed FROM tests")} == {1}
    finally:
        con.close()
