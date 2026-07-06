import datetime as dt

import pytest

from lib.gme_fetch import (ENDPOINT, MARKETS, GmeAuthError,
                           download_zip, fetch_year_cached)


class Resp:
    def __init__(self, status=200, content=b"", text=""):
        self.status_code = status
        self.content = content
        self.text = text

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


def test_download_zip_sends_hardcoded_headers():
    calls = []

    def fetch(url, params=None, headers=None, timeout=None):
        calls.append((url, params, headers))
        return Resp(200, content=b"ZIPBYTES")

    out = download_zip("MGP", "20240101", "20241231", fetch=fetch)
    assert out == b"ZIPBYTES"
    url, params, headers = calls[0]
    assert url == ENDPOINT
    assert headers == {"ModuleId": "12067", "TabId": "1706"}
    assert params["Mercato"] == "MGP" and params["Settore"] == "Prezzi"
    assert params["DataInizio"] == "20240101" and params["DataFine"] == "20241231"


def test_download_zip_401_rescrapes_ids_and_retries():
    calls = []
    page_html = 'blah "ModuleId":99099, "TabId":88088 blah'

    def fetch(url, params=None, headers=None, timeout=None):
        calls.append((url, headers))
        if url == ENDPOINT and headers == {"ModuleId": "12067", "TabId": "1706"}:
            return Resp(401)
        if url == MARKETS["MGP"]["page"]:
            return Resp(200, text=page_html)
        if url == ENDPOINT and headers == {"ModuleId": "99099", "TabId": "88088"}:
            return Resp(200, content=b"OK")
        raise AssertionError(f"unexpected call {url} {headers}")

    assert download_zip("MGP", "20240101", "20240102", fetch=fetch) == b"OK"
    assert len(calls) == 3


def test_download_zip_401_after_rescrape_raises_explicit():
    def fetch(url, params=None, headers=None, timeout=None):
        if url == ENDPOINT:
            return Resp(401)
        return Resp(200, text='"ModuleId":1, "TabId":2')

    with pytest.raises(GmeAuthError, match="re-scraping"):
        download_zip("MGPGAS", "20240101", "20240102", fetch=fetch)


def test_fetch_year_cached_past_year_no_refetch(tmp_path):
    n_calls = []

    def fetch(url, params=None, headers=None, timeout=None):
        n_calls.append(url)
        return Resp(200, content=b"Z1")

    today = dt.date(2026, 6, 10)
    p1 = fetch_year_cached("MGP", 2024, tmp_path, today=today, fetch=fetch)
    assert p1.name == "MGP_2024.zip" and p1.read_bytes() == b"Z1"
    assert len(n_calls) == 1

    def no_fetch(*a, **kw):
        raise AssertionError("network call on warm cache")

    p2 = fetch_year_cached("MGP", 2024, tmp_path, today=today, fetch=no_fetch)
    assert p2 == p1


def test_fetch_year_cached_current_year_partial_replaced(tmp_path):
    def fetch(url, params=None, headers=None, timeout=None):
        return Resp(200, content=b"NEW")

    d1 = dt.date(2026, 6, 9)
    p1 = fetch_year_cached("MGP", 2026, tmp_path, today=d1, fetch=fetch)
    assert p1.name == "MGP_2026.upto-20260609.zip"
    d2 = dt.date(2026, 6, 10)
    p2 = fetch_year_cached("MGP", 2026, tmp_path, today=d2, fetch=fetch)
    assert p2.name == "MGP_2026.upto-20260610.zip"
    assert not p1.exists(), "stale partial must be deleted"
