"""Tests for POST /api/journalists/enrich (auto-add da discovery).
Dedup email OR nome+cognome -> skip; marca enrichment_source; idempotente.

Self-contained: build da schema.sql (NON usa conftest, che ha un bug pre-esistente
— due migration numerate 004 collidono su schema_version.version). Seed locale:
journalist 'j1@test.com' Mario Rossi (IT)."""
import os
import sqlite3
import tempfile
import pytest

BACKEND_DIR = os.path.dirname(os.path.dirname(__file__))
SCHEMA = os.path.join(BACKEND_DIR, "schema.sql")

TOKEN = "testtoken"
HEADERS_ADMIN = {"X-User-Name": "admin_user"}


@pytest.fixture(scope="module")
def client():
    fd, path = tempfile.mkstemp(suffix="_enrich.sqlite")
    os.close(fd)
    os.environ["ACCESS_TOKEN"] = TOKEN
    os.environ["ADMIN_NAMES"] = "admin_user"
    os.environ["DB_PATH"] = path
    conn = sqlite3.connect(path)
    conn.executescript(open(SCHEMA).read())
    conn.execute("INSERT INTO publishers (name, domain, dr, market) VALUES ('TestPub','test.com',80,'IT')")
    conn.execute("INSERT INTO journalists (email, first_name, last_name, publisher_id, market) VALUES ('j1@test.com','Mario','Rossi',1,'IT')")
    conn.commit()
    conn.close()
    import importlib
    import app as app_module
    importlib.reload(app_module)
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c
    try:
        os.unlink(path)
    except OSError:
        pass


def _post(client, path, data):
    sep = "&" if "?" in path else "?"
    return client.post(f"{path}{sep}k={TOKEN}", json=data, headers=HEADERS_ADMIN)


def _get(client, path):
    sep = "&" if "?" in path else "?"
    return client.get(f"{path}{sep}k={TOKEN}", headers=HEADERS_ADMIN)


def test_enrich_requires_list(client):
    r = _post(client, "/api/journalists/enrich", {"candidates": "nope"})
    assert r.status_code == 400


def test_enrich_creates_new_and_marks_source(client):
    r = _post(client, "/api/journalists/enrich", {"candidates": [
        {"email": "enrich.new@test.com", "first_name": "Anna", "last_name": "Verdi",
         "market": "IT", "publisher": "TestPub", "main_topic": "energia"}
    ]})
    assert r.status_code == 200
    assert r.get_json()["created"] == 1
    # provenienza marcata + recuperabile
    j = _get(client, "/api/journalists?search=enrich.new@test.com").get_json()
    rows = j if isinstance(j, list) else j.get("journalists", j.get("data", []))
    match = [x for x in rows if x.get("email") == "enrich.new@test.com"]
    assert match and match[0].get("enrichment_source") == "journalist-finder"


def test_enrich_skips_existing_email(client):
    r = _post(client, "/api/journalists/enrich", {"candidates": [
        {"email": "j1@test.com", "first_name": "Mario", "last_name": "Rossi", "market": "IT"}
    ]})
    assert r.status_code == 200
    body = r.get_json()
    assert body["skipped"] == 1 and body["created"] == 0


def test_enrich_skips_existing_name(client):
    # email nuova ma nome+cognome = seed Mario Rossi -> skip
    r = _post(client, "/api/journalists/enrich", {"candidates": [
        {"email": "mario.different@test.com", "first_name": "mario", "last_name": "ROSSI", "market": "IT"}
    ]})
    assert r.status_code == 200
    body = r.get_json()
    assert body["skipped"] == 1 and body["created"] == 0


def test_enrich_idempotent_rerun(client):
    batch = {"candidates": [
        {"email": "idem@test.com", "first_name": "Idem", "last_name": "Potente", "market": "IT"}
    ]}
    first = _post(client, "/api/journalists/enrich", batch).get_json()
    second = _post(client, "/api/journalists/enrich", batch).get_json()
    assert first["created"] == 1
    assert second["created"] == 0 and second["skipped"] == 1


def test_enrich_reports_bad_rows_without_insert(client):
    r = _post(client, "/api/journalists/enrich", {"candidates": [
        {"email": "no-at-sign", "market": "IT"},
        {"email": "good@test.com", "market": "ZZ"},
    ]})
    assert r.status_code == 200
    body = r.get_json()
    assert body["created"] == 0
    assert len(body["errors"]) == 2
