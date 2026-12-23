# Değişiklik Günlüğü (Changelog)

Bu dosyada `tubitak-2209a-kit` projesindeki önemli değişiklikler en yeniden eskiye doğru [Keep a Changelog](https://keepachangelog.com/tr/1.1.0/) biçiminde kaydedilir.

## [Unreleased]

### Added

- Uzime Studio görsel diliyle uyumlu vektör-yol SVG başlık (`assets/banner.svg`) ve 4 aşamalı çalışma akışı diyagramı (`assets/workflow.svg`).
- Açık kaynak yönetişim belgeleri: [CHANGELOG.md](CHANGELOG.md), [CONTRIBUTING.md](CONTRIBUTING.md) ve [SECURITY.md](SECURITY.md).

### Changed

- `README.md` Uzime Studio tasarım standartlarına (rozetler, hızlı gezinme, "Kitsiz / Kit ile" karşılaştırması, 4 sütunlu mimari özet ve üç adımda başlangıç) göre yenilendi.
- `main` dalı, `v0.1.1` LTS çekirdeği üzerinde kalacak şekilde temizlendi (ayrı geliştirilen v2 araştırma motoru taslak belgeleri `docs/architecture/` bu depodan çıkarıldı).

## [0.1.1] - 2026-12-16

Phase 0 LTS kararlılık ve doğrulama sürümü (`v0.1-tubitak-2026` dalı ile eşlenik).

### Fixed

- `BUG-01`..`BUG-12` çekirdek, doğrulama, dışa aktarım ve rapor tutarlılığı hataları giderildi.
- 6 skill ve `README.md` üzerindeki doküman/komut kaymaları temizlendi; `.claude/skills/` ve `.agents/skills/` tam eşitlendi (`tools/sync_skills.py --check`).
- Depo genelinde satır sonu (LF / Windows `docx_to_pdf.ps1` CRLF) ve UTF-8 hijyeni sağlandı.
- Tüm çevrimdışı test paketi (`235 passed`), `ruff check .` (`0` hata) ve skill eşitleme kapıları doğrulandı.

## [0.1.0] - 2026-04-01

İlk açık sürüm.

### Added

- TÜBİTAK 2209-A 2026 çağrı kuralları (`rules/2209a-2026.json`), resmî sonuç raporu T07 şablonu ve 9 adımlı hazır prompt seti (`prompts/`).
- Claude Code (`.claude/skills/`) ve Codex (`.agents/skills/`) için 25 uzman skill.
- Proje kurulumu, kaynak doğrulama, kaynakça, çağrı izleme, yazım/biçim/tutarlılık denetimi, istatistik, grafik ve DOCX/PDF üretimi için 21 araç/yardımcı (`tools/`).
- Windows, macOS ve Linux üzerinde çalışan GitHub Actions CI hattı.
