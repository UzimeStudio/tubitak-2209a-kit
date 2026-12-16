"""verify_source.py testleri: AĞSIZ. Künye servisleri sahte yanıtlarla taklit edilir."""

from __future__ import annotations

import hashlib
import io
import json
import urllib.error

import verify_source


def _rec(source, title, year, authors, doi=None):
    return {
        "source": source,
        "title": title,
        "year": year,
        "authors": authors,
        "venue": "Örnek Dergi",
        "doi": doi,
        "url": None,
    }


def _patch_providers(monkeypatch, crossref=None, openalex=None, s2=None, resolves=True):
    """Ağ çağrısı yapan tüm fonksiyonları sahte yanıtlarla değiştirir."""
    monkeypatch.setattr(verify_source, "crossref", lambda doi, title: list(crossref or []))
    monkeypatch.setattr(verify_source, "openalex", lambda doi, title: list(openalex or []))
    monkeypatch.setattr(verify_source, "semantic_scholar", lambda doi, title: list(s2 or []))
    monkeypatch.setattr(verify_source, "doi_resolves", lambda doi: resolves)


class _FakeResponse:
    def __init__(self, payload: dict):
        self._raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self) -> bytes:
        return self._raw


def test_similarity_altbaslik():
    uzun = "Bir calisma hakkinda detayli bir inceleme ve sonuclar"
    kisa = "Bir calisma hakkinda detayli bir inceleme"
    assert verify_source.similarity(kisa, uzun) >= 0.90


def test_verified_iki_kaynak_uyusur(monkeypatch):
    t = "Örnek başlık uzun yeterli olacak şekilde yazıldı"
    _patch_providers(
        monkeypatch,
        crossref=[_rec("crossref", t, 2020, ["Yılmaz"])],
        openalex=[_rec("openalex", t, 2020, ["Yılmaz"])],
    )
    res = verify_source.verify(None, t, 2020, "Yılmaz", use_s2=False)
    assert res["status"] == "VERIFIED"
    assert set(res["agreeing_sources"]) == {"crossref", "openalex"}


def test_partial_tek_kaynak(monkeypatch):
    t = "Örnek başlık uzun yeterli olacak şekilde yazıldı"
    _patch_providers(monkeypatch, crossref=[_rec("crossref", t, 2020, ["Yılmaz"])])
    res = verify_source.verify(None, t, 2020, "Yılmaz", use_s2=False)
    assert res["status"] == "PARTIAL"


def test_not_found(monkeypatch):
    _patch_providers(monkeypatch)
    res = verify_source.verify(None, "Hiçbir yerde olmayan başlık metni uzun", 2020, None, use_s2=False)
    assert res["status"] == "NOT_FOUND"


def test_conflict_yil_celisir(monkeypatch):
    # DOI sorgusunda kayıt title ile elenmez; yıl çelişkisi CONFLICT olarak raporlanır.
    t = "Örnek başlık uzun yeterli olacak şekilde yazıldı"
    _patch_providers(
        monkeypatch,
        crossref=[_rec("crossref", t, 2010, ["Yılmaz"], doi="10.1/x")],
        openalex=[_rec("openalex", t, 2010, ["Yılmaz"], doi="10.1/x")],
    )
    res = verify_source.verify("10.1/x", t, 2020, "Yılmaz", use_s2=False)
    assert res["status"] == "CONFLICT"
    assert any("yıl" in i for i in res["issues"])


def test_doi_cozumlenmezse_sorun(monkeypatch):
    t = "Örnek başlık uzun yeterli olacak şekilde yazıldı"
    _patch_providers(
        monkeypatch,
        crossref=[_rec("crossref", t, 2020, ["Yılmaz"], doi="10.1/x")],
        openalex=[_rec("openalex", t, 2020, ["Yılmaz"], doi="10.1/x")],
        resolves=False,
    )
    res = verify_source.verify(None, t, 2020, "Yılmaz", use_s2=False)
    assert res["status"] == "CONFLICT"
    assert any("çözümlenmiyor" in i for i in res["issues"])


def test_get_ag_yapmaz(monkeypatch, tmp_kit):
    # _get önbellekte varsa ağ açmaz; sahte önbellek girdisi koyup kontrol ederiz.
    url = "https://api.crossref.org/works/test"
    cache = tmp_kit.paths["cache"]
    cache.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(url.encode()).hexdigest()[:24]
    (cache / f"{key}.json").write_text(
        json.dumps({"url": url, "body": {"ok": True}}), encoding="utf-8"
    )

    def _patla(*a, **k):
        raise AssertionError("ağ erişimi denendi")

    monkeypatch.setattr(verify_source.urllib.request, "urlopen", _patla)
    assert verify_source._get(url) == {"ok": True}


# --- BUG-02: OPENALEX_API_KEY başlıkta gönderilir; disk önbelleğine ve stderr'e sızmaz ---


def test_openalex_key_header_only_and_no_cache_or_stderr_leak(monkeypatch, tmp_kit, capsys):
    secret = "secret-test-key"
    monkeypatch.setenv("OPENALEX_API_KEY", secret)
    seen_requests = []

    work_payload = {
        "title": "Örnek başlık uzun yeterli olacak şekilde yazıldı",
        "publication_year": 2020,
        "authorships": [{"author": {"display_name": "Ali Yılmaz"}}],
        "primary_location": {"source": {"display_name": "Örnek Dergi"}},
        "doi": "https://doi.org/10.1234/ornek",
        "id": "https://openalex.org/W1",
    }

    def fake_urlopen(req, timeout=30):
        seen_requests.append(req)
        if "/works/doi:" in req.full_url:
            return _FakeResponse(work_payload)
        return _FakeResponse({"results": [work_payload]})

    monkeypatch.setattr(verify_source.urllib.request, "urlopen", fake_urlopen)

    by_doi = verify_source.openalex("10.1234/ornek", None)
    by_title = verify_source.openalex(None, "Örnek başlık")
    assert len(by_doi) == 1 and by_doi[0]["doi"] == "10.1234/ornek"
    assert len(by_title) == 1

    assert len(seen_requests) == 2
    for req in seen_requests:
        assert secret not in req.full_url
        assert "api_key" not in req.full_url.lower()
        assert req.get_header("Authorization") == f"Bearer {secret}"

    cache_files = list(tmp_kit.paths["cache"].glob("*.json"))
    assert len(cache_files) == 2
    for cf in cache_files:
        text = cf.read_text(encoding="utf-8")
        assert secret not in text
        assert "api_key" not in text.lower()

    assert secret not in capsys.readouterr().err


def test_openalex_key_never_leaks_on_http_or_network_error(monkeypatch, tmp_kit, capsys):
    secret = "secret-test-key"
    monkeypatch.setenv("OPENALEX_API_KEY", secret)

    def fail_http(req, timeout=30):
        raise urllib.error.HTTPError(req.full_url, 500, "Internal Server Error", {}, io.BytesIO(b""))

    monkeypatch.setattr(verify_source.urllib.request, "urlopen", fail_http)
    assert verify_source.openalex("10.1234/err500", None) == []
    err1 = capsys.readouterr().err
    assert "HTTP 500" in err1
    assert secret not in err1

    def fail_net(req, timeout=30):
        raise urllib.error.URLError(f"bağlantı hatası {secret}")

    monkeypatch.setattr(verify_source.urllib.request, "urlopen", fail_net)
    assert verify_source.openalex(None, "Ağ hatası başlığı") == []
    err2 = capsys.readouterr().err
    assert "[uyarı]" in err2
    assert secret not in err2

    # Doğrudan api_key sorgu parametreli URL gelse bile _sanitize_url temizler.
    def fail_timeout(req, timeout=30):
        raise TimeoutError("zaman aşımı")

    monkeypatch.setattr(verify_source.urllib.request, "urlopen", fail_timeout)
    assert verify_source._get(f"https://api.openalex.org/works?search=x&api_key={secret}") is None
    err3 = capsys.readouterr().err
    assert "[uyarı]" in err3
    assert secret not in err3
    assert "api_key=" not in err3

    for cf in tmp_kit.paths["cache"].glob("*.json"):
        assert secret not in cf.read_text(encoding="utf-8")


def test_openalex_cache_key_survives_key_rotation(monkeypatch, tmp_kit):
    calls = 0

    def fake_urlopen(req, timeout=30):
        nonlocal calls
        calls += 1
        return _FakeResponse(
            {
                "title": "Döndürülen anahtar testi",
                "publication_year": 2021,
                "authorships": [{"author": {"display_name": "Can Demir"}}],
                "primary_location": {"source": {"display_name": "Dergi"}},
                "doi": "https://doi.org/10.1234/rot",
                "id": "https://openalex.org/W2",
            }
        )

    monkeypatch.setattr(verify_source.urllib.request, "urlopen", fake_urlopen)

    monkeypatch.setenv("OPENALEX_API_KEY", "secret-test-key-v1")
    first = verify_source.openalex("10.1234/rot", None)
    assert calls == 1

    monkeypatch.setenv("OPENALEX_API_KEY", "secret-test-key-v2")
    second = verify_source.openalex("10.1234/rot", None)
    assert calls == 1  # anahtar değişse de önbellek isabeti korunur
    assert first == second

    cache_files = list(tmp_kit.paths["cache"].glob("*.json"))
    assert len(cache_files) == 1
    body = cache_files[0].read_text(encoding="utf-8")
    assert "secret-test-key-v1" not in body
    assert "secret-test-key-v2" not in body

    assert (
        verify_source._sanitize_url("https://api.openalex.org/works?search=abc&api_key=k1")
        == verify_source._sanitize_url("https://api.openalex.org/works?search=abc&api_key=k2")
        == "https://api.openalex.org/works?search=abc"
    )


# --- BUG-03: doi_resolves geçici ağ/timeout/5xx hatasını kesin 404'ten ayırır ---


def test_doi_resolves_timeout_returns_none_and_avoids_false_conflict(monkeypatch, tmp_kit, capsys):
    def raise_timeout(req, timeout=30):
        raise TimeoutError("timed out")

    monkeypatch.setattr(verify_source.urllib.request, "urlopen", raise_timeout)
    assert verify_source.doi_resolves("10.1234/timeout") is None
    assert "[uyarı]" in capsys.readouterr().err

    t = "Örnek başlık uzun yeterli olacak şekilde yazıldı"
    monkeypatch.setattr(
        verify_source, "crossref", lambda doi, title: [_rec("crossref", t, 2020, ["Yılmaz"], doi="10.1234/timeout")]
    )
    monkeypatch.setattr(
        verify_source, "openalex", lambda doi, title: [_rec("openalex", t, 2020, ["Yılmaz"], doi="10.1234/timeout")]
    )
    monkeypatch.setattr(verify_source, "semantic_scholar", lambda doi, title: [])

    res = verify_source.verify("10.1234/timeout", t, 2020, "Yılmaz", use_s2=False)
    assert res["status"] == "PARTIAL"
    assert res["status"] != "CONFLICT"
    assert res["issues"] == []
    assert res["warnings"]
    assert all(r["doi_resolves"] is None for r in res["records"])


def test_doi_resolves_404_vs_5xx_and_response_code(monkeypatch, tmp_kit):
    def resp_404(req, timeout=30):
        raise urllib.error.HTTPError(req.full_url, 404, "Not Found", {}, io.BytesIO(b""))

    monkeypatch.setattr(verify_source.urllib.request, "urlopen", resp_404)
    assert verify_source.doi_resolves("10.1234/missing404") is False

    def resp_503(req, timeout=30):
        raise urllib.error.HTTPError(req.full_url, 503, "Service Unavailable", {}, io.BytesIO(b""))

    monkeypatch.setattr(verify_source.urllib.request, "urlopen", resp_503)
    assert verify_source.doi_resolves("10.1234/server503") is None

    monkeypatch.setattr(
        verify_source.urllib.request, "urlopen", lambda req, timeout=30: _FakeResponse({"responseCode": 100})
    )
    assert verify_source.doi_resolves("10.1234/badcode") is False

    monkeypatch.setattr(
        verify_source.urllib.request, "urlopen", lambda req, timeout=30: _FakeResponse({"responseCode": 1})
    )
    assert verify_source.doi_resolves("10.1234/goodcode") is True
