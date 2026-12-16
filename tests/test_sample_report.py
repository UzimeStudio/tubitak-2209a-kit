"""sample_report.py testleri: geçerli/bozuk örnek rapor + geçici PNG temizliği (BUG-09)."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

import check_report
import pytest
import sample_report

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def sample_kit(tmp_kit):
    """tmp_kit içine resmî T07 şablonunu kopyalar; gerçek report/final klasörüne dokunulmaz."""
    shutil.copy(
        REPO_ROOT / "project" / "official-report-template.docx",
        tmp_kit.paths["report_template"],
    )
    return tmp_kit


def test_sample_report_valid_zero_issues(sample_kit, tmp_path):
    out = sample_report.build(broken=False, out=tmp_path / "valid.docx")
    assert out.exists()
    rep = check_report.check(out)
    assert rep["problems"] == [], rep["problems"]
    assert rep["captions"] == {"Şekil": [1], "Tablo": [1]}
    assert rep["reference_entries"] == len(sample_report.REFERENCES)


def test_sample_report_broken_reports_issues(sample_kit, tmp_path):
    out = sample_report.build(broken=True, out=tmp_path / "broken.docx")
    assert out.exists()
    rep = check_report.check(out)
    assert len(rep["problems"]) > 0
    joined = "\n".join(rep["problems"])
    assert "Tablo 2" in joined
    assert "DOĞRULANMADI" in joined
    assert "Ozturk" in joined or "Öztürk" in joined


def test_sample_report_does_not_leak_temp_png_on_success(sample_kit, tmp_path, monkeypatch):
    png_dir = tmp_path / "png_tmp"
    png_dir.mkdir()
    created: list[Path] = []
    real_mkstemp = tempfile.mkstemp

    def tracked_mkstemp(*args, **kwargs):
        kwargs["dir"] = str(png_dir)
        fd, name = real_mkstemp(*args, **kwargs)
        created.append(Path(name))
        return fd, name

    monkeypatch.setattr(tempfile, "mkstemp", tracked_mkstemp)

    out = sample_report.build(broken=False, out=tmp_path / "clean.docx")
    assert out.exists()
    assert len(created) == 1
    assert not created[0].exists()
    assert list(png_dir.glob("kit_sample_figure_*.png")) == []


def test_sample_report_does_not_leak_temp_png_on_error(sample_kit, tmp_path, monkeypatch):
    png_dir = tmp_path / "png_err"
    png_dir.mkdir()
    created: list[Path] = []
    real_mkstemp = tempfile.mkstemp

    def tracked_mkstemp(*args, **kwargs):
        kwargs["dir"] = str(png_dir)
        fd, name = real_mkstemp(*args, **kwargs)
        created.append(Path(name))
        return fd, name

    def fail_figure(self, *args, **kwargs):
        raise RuntimeError("şekil ekleme hatası")

    monkeypatch.setattr(tempfile, "mkstemp", tracked_mkstemp)
    monkeypatch.setattr(sample_report.SectionWriter, "figure", fail_figure)

    with pytest.raises(RuntimeError, match="şekil ekleme hatası"):
        sample_report.build(broken=False, out=tmp_path / "failed.docx")

    assert len(created) == 1
    assert not created[0].exists()
    assert list(png_dir.glob("kit_sample_figure_*.png")) == []
