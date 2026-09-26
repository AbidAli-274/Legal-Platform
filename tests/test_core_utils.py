import pytest

from core.utils import content_hash, normalize_domain


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("https://www.Example.com/careers", "example.com"),
        ("example.com", "example.com"),
        ("  EXAMPLE.com:8080/path ", "example.com"),
        ("http://sub.example.co.uk", "sub.example.co.uk"),
        ("", ""),
        (None, ""),
    ],
)
def test_normalize_domain(raw, expected):
    assert normalize_domain(raw) == expected


def test_content_hash_ignores_whitespace_differences():
    assert content_hash("a   b\n c") == content_hash("a b c")


def test_content_hash_differs_for_different_text():
    assert content_hash("a") != content_hash("b")


def test_content_hash_handles_empty():
    assert len(content_hash(None)) == 64
