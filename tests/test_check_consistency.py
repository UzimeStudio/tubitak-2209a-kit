"""check_consistency.py testleri. Kurgusal proposal/TYBS md'leri kullanır."""

from __future__ import annotations

import json

import config

REPO_ROOT = config.ROOT  # tmp_kit monkeypatch'inden ÖNCE okunur; gerçek repo kökü.

CONSISTENT = """# Belge

## Başlık

ÖRNEK Başlık

## 1.1 Önem

anahtar1 ve anahtar2 burada geçer. Ada Yürütücü ve Danışman Hoca ekiptedir.
Örneklem %30 düzeyindedir.

## 3.1 Çalışma Takvimi

| Proje Süresi (Ay) | Faaliyetler | Kim | Katkı |
| --- | --- | --- | --- |
| 1-9 | İP1 | Ada Yürütücü | %100 |

## Hipotezler

- H1 (keşifsel): Bir örnek hipotez tanımı.
"""


def _set_project(tmp_kit, **overrides):
    p = json.loads(tmp_kit.paths["project_config"].read_text(encoding="utf-8"))
    p.pop("_note", None)
    p["project"]["title"] = "ÖRNEK Başlık"
    p["project"]["keywords"] = ["anahtar1", "anahtar2"]
    p["team"]["lead"]["name"] = "Ada Yürütücü"
    p["team"]["advisor"]["name"] = "Danışman Hoca"
    p["timeline"]["duration_months"] = 9
    p["budget"]["total_tl"] = 10000
    p["budget"]["items"] = {"Makine Teçhizat": 6000, "Hizmet Alımı": 4000, "Sarf Malzemesi": 0, "Ulaşım": 0}
    for dotted, value in overrides.items():
        cur = p
        parts = dotted.split(".")
        for part in parts[:-1]:
            cur = cur.setdefault(part, {})
        cur[parts[-1]] = value
    tmp_kit.paths["project_config"].write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    config.project.cache_clear()


def _write(tmp_kit, proposal_text, tybs_text):
    pr = tmp_kit.paths["report_drafts"] / "proposal.md"
    tb = tmp_kit.paths["report_tybs"] / "tybs-application.md"
    pr.parent.mkdir(parents=True, exist_ok=True)
    tb.parent.mkdir(parents=True, exist_ok=True)
    pr.write_text(proposal_text, encoding="utf-8")
    tb.write_text(tybs_text, encoding="utf-8")


def test_consistent_docs_no_problems(tmp_kit):
    import check_consistency as cc
    _set_project(tmp_kit)
    _write(tmp_kit, CONSISTENT, CONSISTENT)
    rep = cc.check()
    assert rep["problems"] == [], rep["problems"]


def test_duration_mismatch_detected(tmp_kit):
    import check_consistency as cc
    _set_project(tmp_kit)
    bad_tybs = CONSISTENT.replace("| 1-9 |", "| 1-12 |")
    _write(tmp_kit, CONSISTENT, bad_tybs)
    rep = cc.check()
    assert any("Süre uyuşmazlığı" in p for p in rep["problems"])


def test_budget_items_mismatch_detected(tmp_kit):
    import check_consistency as cc
    _set_project(tmp_kit, **{"budget.items": {"Makine Teçhizat": 1000, "Hizmet Alımı": 1000}})
    _write(tmp_kit, CONSISTENT, CONSISTENT)
    rep = cc.check()
    assert any("kalemler toplamı" in p for p in rep["problems"])


def test_placeholder_detected(tmp_kit):
    import check_consistency as cc
    _set_project(tmp_kit)
    bad = CONSISTENT.replace("Bir örnek hipotez tanımı.", "TODO: doldurulacak.")
    _write(tmp_kit, bad, CONSISTENT)
    rep = cc.check()
    assert any("Yer tutucu" in p and "TODO" in p for p in rep["problems"])


def test_undefined_identifier_detected(tmp_kit):
    import check_consistency as cc
    _set_project(tmp_kit)
    bad = CONSISTENT.replace("- H1 (keşifsel): Bir örnek hipotez tanımı.", "H1 sonucu burada tartışılır.")
    _write(tmp_kit, bad, CONSISTENT)
    rep = cc.check()
    assert any("Tanımsız kimlik" in p and "H1" in p for p in rep["problems"])


def test_numeric_diff_between_docs_warns(tmp_kit):
    import check_consistency as cc
    _set_project(tmp_kit)
    bad_tybs = CONSISTENT.replace("Örneklem %30 düzeyindedir.", "Örneklem %40 düzeyindedir.")
    _write(tmp_kit, CONSISTENT, bad_tybs)
    rep = cc.check()
    assert any("sayısal değerler farklı" in w for w in rep["warnings"])


def test_result_language_warns(tmp_kit):
    import check_consistency as cc
    _set_project(tmp_kit)
    bad = CONSISTENT.replace("Örneklem %30 düzeyindedir.", "Etki tespit edilmiştir.")
    _write(tmp_kit, bad, CONSISTENT)
    rep = cc.check()
    assert any("Sonuç dili" in w for w in rep["warnings"])


def test_untouched_template_gives_one_note_not_warning_flood(tmp_kit):
    """Şablondan yeni açılmış taslak: başlık/ekip/anahtar kelime uyarısı yerine tek not."""
    import check_consistency as cc
    _set_project(tmp_kit)
    for name in ("proposal.md", "tybs-application.md"):
        src = (REPO_ROOT / "templates" / name).read_text(encoding="utf-8")
        (tmp_kit.paths["templates"] / name).write_text(src, encoding="utf-8")
    _write(
        tmp_kit,
        (tmp_kit.paths["templates"] / "proposal.md").read_text(encoding="utf-8"),
        (tmp_kit.paths["templates"] / "tybs-application.md").read_text(encoding="utf-8"),
    )
    rep = cc.check()
    assert any("hâlâ boş şablon" in w for w in rep["warnings"])
    assert not any("geçmiyor" in w for w in rep["warnings"]), rep["warnings"]


def test_long_title_truncation_is_marked(tmp_kit):
    import check_consistency as cc
    long_title = "Uzun başlık " * 10
    _set_project(tmp_kit, **{"project.title": long_title.strip()})
    _write(tmp_kit, CONSISTENT, CONSISTENT)
    rep = cc.check()
    assert any("…'" in w for w in rep["warnings"] if "başlığı" in w)


REALISTIC_PROPOSAL = """# Özet

ÖRNEK Başlık anahtar1 anahtar2 Ada Yürütücü Danışman Hoca. Genel hedef %90 doğruluktur.

# 1. Giriş

## 1.1. Problem ve önemi

Kapsam içinde %15 eksiklik gözlenmektedir.

## 1.2. Kuramsal/teknik çerçeve ve sınır

Eşik değeri 0.75 olarak alınır.

# 2. Literatür

Önceki çalışmalarda %20 hata oranı bildirilmiştir.

# 3. Amaç, Araştırma Soruları ve Hipotezler

Amaç %90 doğruluğa ulaşmaktır.

- H1 (keşifsel): Örnek hipotez.

# 4. Yöntem

Ana protokolde %85 başarı hedeflenir.

## 4.3. Örneklem / katılımcı / veri toplama

Örneklem 5000 TL maliyetli sensörle 0.80 eşiğinde ölçülür.

# 5. Proje Yönetimi

Yönetim özeti 300 puanlık iç izleme notu.

## 5.1. Çalışma takvimi (iş paketleri)

| İş paketi | Ay | Görev dağılımı | Başarı ölçütü | Katkı |
| --- | --- | --- | --- | --- |
| İP1 | 1-4 | Ada Yürütücü | Tasarım | %50 |
| İP2 | 5-9 | Ada Yürütücü | Uygulama | %50 |

## 5.3. Risk yönetimi

Gecikme riski %10 tamponla yönetilir.

## 5.4. Araştırma olanakları

Mevcut cihaz 2000 TL değerindedir.

# 6. Etik, Veri Yönetimi ve Sınırlılıklar

Etik kapsamda %5 kayıp öngörülür.

# 7. Beklenen Çıktılar ve Yaygın Etki

Yaygın etki kapsamında %25 verim artışı öngörülür.
"""

REALISTIC_TYBS = """## Başlık

ÖRNEK Başlık

## Anahtar Kelimeler

anahtar1, anahtar2

## Özet

ÖRNEK Başlık anahtar1 anahtar2 Ada Yürütücü Danışman Hoca. Genel hedef %90 doğruluktur.

## 1.1 Konunun Önemi ve Araştırma Önerisinin Bilimsel Niteliği

Kapsam içinde %15 eksiklik, 0.75 eşik ve önceki çalışmalarda %20 hata oranı bildirilmiştir.

- H1 (keşifsel): Örnek hipotez.

## 1.2 Amaç ve Hedefler

Amaç %90 doğruluğa ulaşmaktır.

## 2. Yöntem

Ana protokolde %85 başarı hedeflenir. Örneklem 5000 TL maliyetli sensörle 0.80 eşiğinde ölçülür.

## 3.1 Çalışma Takvimi

| Proje Süresi (Ay) | Faaliyetler | Kim | Başarı Ölçütü ve Katkısı |
| --- | --- | --- | --- |
| 1-4 | İP1 | Ada Yürütücü | Tasarım — %50 |
| 5-9 | İP2 | Ada Yürütücü | Uygulama — %50 |

## 3.2 Risk Yönetimi

Gecikme riski %10 tamponla yönetilir.

## 3.3 Araştırma Olanakları

Mevcut cihaz 2000 TL değerindedir.

## 4. Araştırma Önerisinin Yaygın Etkisi

Yaygın etki kapsamında %25 verim artışı öngörülür.

## 5. Belirtmek İstediğiniz Diğer Konular

Ek not: 999 puanlık dış değerlendirme örneği.

## 6. Ekler

Ek belgede %99 ölçek örneği.
"""


def test_section_key_strips_trailing_dot():
    """BUG-07: _section_key sondaki noktayı temizler ('1.1.' == '1.1', '2.' == '2')."""
    import check_consistency as cc

    assert cc._section_key("1.1. Problem ve önemi") == "1.1"
    assert cc._section_key("1.1 Konunun Önemi") == "1.1"
    assert cc._section_key("2. Literatür") == "2"
    assert cc._section_key("2. Yöntem") == "2"
    assert cc._section_key("5.1. Çalışma takvimi (iş paketleri)") == "5.1"
    assert cc._section_key("3.1 Çalışma Takvimi") == "3.1"
    assert cc._section_key("Özet") == "özet"


def test_lit_vs_method_and_full_templates_no_false_positive(tmp_kit):
    """BUG-07: 2. Literatür vs 2. Yöntem (ve 4/5/6 çiftleri) yanlış pozitif üretmemeli."""
    import check_consistency as cc

    _set_project(tmp_kit)
    _write(tmp_kit, REALISTIC_PROPOSAL, REALISTIC_TYBS)
    rep = cc.check()
    numeric_warns = [w for w in rep["warnings"] if "sayısal değerler farklı" in w]
    assert numeric_warns == [], numeric_warns

    # Yalnız 2. Literatür (%20) vs 2. Yöntem (%85) içeren en küçük durum da sıfır uyarı vermeli.
    min_prop = "## 2. Literatür\n\nÖnceki oran %20.\n"
    min_tybs = "## 2. Yöntem\n\nHedef oran %85.\n"
    _write(tmp_kit, min_prop, min_tybs)
    rep_min = cc.check()
    assert not any("sayısal değerler farklı" in w for w in rep_min["warnings"]), rep_min["warnings"]


def test_method_4_vs_2_numeric_mismatch_caught(tmp_kit):
    """BUG-07: proposal 4. Yöntem (ve 4.x alt bölümü) ↔ TYBS 2. Yöntem farkı yakalanmalı."""
    import check_consistency as cc

    _set_project(tmp_kit)
    bad_tybs = REALISTIC_TYBS.replace("0.80 eşiğinde", "0.95 eşiğinde")
    _write(tmp_kit, REALISTIC_PROPOSAL, bad_tybs)
    rep = cc.check()
    method_warns = [w for w in rep["warnings"] if "sayısal değerler farklı" in w and "Yöntem" in w]
    assert method_warns, rep["warnings"]
    assert "0.80" in method_warns[0] and "0.95" in method_warns[0]


def test_workplan_5_1_vs_3_1_numeric_mismatch_caught(tmp_kit):
    """BUG-07: proposal 5.1 ↔ TYBS 3.1 Çalışma Takvimi sayısal farkı yakalanmalı."""
    import check_consistency as cc

    _set_project(tmp_kit)
    bad_tybs = REALISTIC_TYBS.replace("Tasarım — %50", "Tasarım — %60").replace(
        "Uygulama — %50", "Uygulama — %40"
    )
    _write(tmp_kit, REALISTIC_PROPOSAL, bad_tybs)
    rep = cc.check()
    wp_warns = [w for w in rep["warnings"] if "sayısal değerler farklı" in w and "Takvim" in w]
    assert wp_warns, rep["warnings"]
    assert "%50" in wp_warns[0] and "%60" in wp_warns[0]


def test_semantic_roles_catch_1_1_and_3_vs_1_2_and_7_vs_4(tmp_kit):
    """BUG-07: 1.1.↔1.1, 3.↔1.2 ve 7.↔4. sayısal farkları da yakalanmalı."""
    import check_consistency as cc

    _set_project(tmp_kit)
    bad_tybs = (
        REALISTIC_TYBS.replace("%15 eksiklik", "%18 eksiklik")
        .replace("Amaç %90 doğruluğa", "Amaç %95 doğruluğa")
        .replace("%25 verim artışı", "%35 verim artışı")
    )
    _write(tmp_kit, REALISTIC_PROPOSAL, bad_tybs)
    rep = cc.check()
    warns = [w for w in rep["warnings"] if "sayısal değerler farklı" in w]
    assert any("%15" in w and "%18" in w for w in warns), warns
    assert any("%90" in w and "%95" in w for w in warns), warns
    assert any("%25" in w and "%35" in w for w in warns), warns
