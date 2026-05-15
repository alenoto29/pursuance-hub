import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
lib = importlib.import_module("_lib")


def test_normalize_url_adds_trailing_slash():
    assert lib.normalize_url("https://www.papernest.it/luce-gas/bolletta") == \
        "https://www.papernest.it/luce-gas/bolletta/"


def test_normalize_url_strips_fragment_and_query():
    assert lib.normalize_url("https://www.papernest.it/luce-gas/?utm=x#sezione") == \
        "https://www.papernest.it/luce-gas/"


def test_normalize_url_forces_https_www_host():
    assert lib.normalize_url("http://papernest.it/luce-gas/") == \
        "https://www.papernest.it/luce-gas/"


def test_is_internal_true_for_papernest():
    assert lib.is_internal("https://www.papernest.it/luce-gas/") is True


def test_is_internal_false_for_external():
    assert lib.is_internal("https://www.google.com/") is False


def test_is_internal_false_for_fragment_only():
    assert lib.is_internal("#sezione") is False


def test_is_internal_true_for_protocol_relative_papernest():
    assert lib.is_internal("//www.papernest.it/luce-gas/") is True


def test_is_internal_false_for_protocol_relative_external():
    assert lib.is_internal("//www.google.com/") is False


if __name__ == "__main__":
    test_normalize_url_adds_trailing_slash()
    test_normalize_url_strips_fragment_and_query()
    test_normalize_url_forces_https_www_host()
    test_is_internal_true_for_papernest()
    test_is_internal_false_for_external()
    test_is_internal_false_for_fragment_only()
    test_is_internal_true_for_protocol_relative_papernest()
    test_is_internal_false_for_protocol_relative_external()
    print("test_lib: PASS")
