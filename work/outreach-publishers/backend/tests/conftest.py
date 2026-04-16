"""Shared fixtures for API tests."""
import os
import sys
import tempfile
import sqlite3
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

os.environ["ACCESS_TOKEN"] = "testtoken"
os.environ["ADMIN_NAMES"] = "admin_user"

SCHEMA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "migrations", "001_initial.sql")


@pytest.fixture(scope="session")
def db_file():
    fd, path = tempfile.mkstemp(suffix=".sqlite")
    os.close(fd)
    os.environ["DB_PATH"] = path

    conn = sqlite3.connect(path)
    conn.executescript(open(SCHEMA_PATH).read())
    conn.execute("INSERT INTO publishers (name, domain, dr, market) VALUES ('TestPub','test.com',80,'IT')")
    conn.execute("INSERT INTO publishers (name, domain, dr, market) VALUES ('TestPubES','es.com',75,'ES')")
    conn.execute("INSERT INTO journalists (email, first_name, last_name, publisher_id, market) VALUES ('j1@test.com','Mario','Rossi',1,'IT')")
    conn.execute("INSERT INTO campaigns (name, market) VALUES ('TestCamp','IT')")
    conn.commit()
    conn.close()

    yield path

    try:
        os.unlink(path)
    except OSError:
        pass


@pytest.fixture(scope="session")
def client(db_file):
    import app as app_module
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c


@pytest.fixture(scope="session")
def fuzz_db():
    fd, path = tempfile.mkstemp(suffix="_fuzz.sqlite")
    os.close(fd)
    fuzz_db_path = path
    os.environ["DB_PATH"] = fuzz_db_path

    conn = sqlite3.connect(fuzz_db_path)
    conn.executescript(open(SCHEMA_PATH).read())
    conn.execute("INSERT INTO publishers (name, domain, dr, market) VALUES ('FuzzPub','fuzz.com',60,'IT')")
    conn.execute("INSERT INTO journalists (email, first_name, market) VALUES ('fuzz@test.com','Fuzz','IT')")
    conn.commit()
    conn.close()

    yield fuzz_db_path

    try:
        os.unlink(fuzz_db_path)
    except OSError:
        pass


@pytest.fixture(scope="session")
def fuzz_client(fuzz_db):
    import importlib
    import app as app_module
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c
