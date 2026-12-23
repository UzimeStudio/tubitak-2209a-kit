# Katkı Rehberi

`tubitak-2209a-kit` projesine katkı sağlamak istediğiniz için teşekkür ederiz. Bu rehber, hata bildirimi, çağrı kuralı güncellemesi ve kod/skill katkıları için temel beklentileri özetler.

## Hata Bildirimi ve Kural Güncellemeleri

- **Hata veya eksiklik:** Yeniden üretilebilir adımları, işletim sisteminizi (Windows/macOS/Linux) ve mümkünse ilgili komut çıktısını içeren bir GitHub Issue açın.
- **TÜBİTAK 2209-A kural değişikliği:** Resmî TÜBİTAK belgesinin bağlantısını, belge adını ve ilgili madde/sayfa numarasını mutlaka belirtin. Kurallar yalnızca resmî belgelere dayanılarak `rules/2209a-<yıl>.json` dosyasına işlenir.

## Pull Request Akışı

1. Depoyu forklayın ve `main` dalından anlamlı bir dal açın (ör. `fix/tybs-word-limit` veya `docs/setup-clarification`).
2. Skill değişikliği yaptıysanız **yalnızca `.claude/skills/` altını düzenleyin** ve ardından eşitleme betiğini çalıştırın:
   ```bash
   uv run python tools/sync_skills.py
   ```
3. Göndermeden önce yerel kalite kapılarının tamamından geçtiğinizden emin olun:
   ```bash
   uv run --group dev ruff check .
   uv run python tools/sync_skills.py --check
   uv run --group dev pytest -q
   ```
4. Kişisel başvuru verisi, gerçek öğrenci/danışman kimlik bilgisi, API anahtarı veya geçici dosya (`project.json`, `.venv/`, `.pytest_cache/`) içermediğini doğrulayın.

## Sınırlar ve Lisans

- Gönderilen katkılar [MIT Lisansı](LICENSE) kapsamında değerlendirilir.
- TÜBİTAK ile resmî bir bağ yoktur; kural yorumları ile resmî zorunluluklar her zaman ayrı işaretlenir.
