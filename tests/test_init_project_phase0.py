"""Faz 0 (BUG-06) init_project.py --set-json tip denetimi regresyon testleri."""

from __future__ import annotations

import json
from pathlib import Path

import config
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def _fresh_example(tmp_kit) -> None:
    src = json.loads((REPO_ROOT / "project.example.json").read_text(encoding="utf-8"))
    tmp_kit.paths["project_example"].parent.mkdir(parents=True, exist_ok=True)
    tmp_kit.paths["project_example"].write_text(json.dumps(src, ensure_ascii=False), encoding="utf-8")
    config.project.cache_clear()


def _run_init(monkeypatch, argv: list[str]) -> int:
    import init_project

    monkeypatch.setattr("sys.argv", ["init_project.py", *argv])
    return init_project.main()


@pytest.mark.parametrize(
    "payload",
    [
        {"not": "a list"},
        "bir, iki, üç",
        "tekkelime",
        42,
        None,
    ],
)
def test_set_json_keywords_rejects_non_list(tmp_kit, monkeypatch, capsys, payload):
    """BUG-06: --set-json project.keywords=<not_a_list.json> çıkış 2 verir ve project.json değişmez."""
    _fresh_example(tmp_kit)
    before = tmp_kit.paths["project_config"].read_bytes()

    bad_file = tmp_kit.root / "not_a_list.json"
    bad_file.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    rc = _run_init(monkeypatch, ["--set-json", f"project.keywords={bad_file}"])
    assert rc == 2
    assert "liste" in capsys.readouterr().err
    assert tmp_kit.paths["project_config"].read_bytes() == before


@pytest.mark.parametrize(
    "field",
    ["team.members", "ai_tools", "checks.extra_brands", "checks.internal_id_patterns"],
)
def test_set_json_other_list_fields_reject_dict(tmp_kit, monkeypatch, capsys, field):
    _fresh_example(tmp_kit)
    before = tmp_kit.paths["project_config"].read_bytes()

    bad_file = tmp_kit.root / "dict.json"
    bad_file.write_text(json.dumps({"a": 1}), encoding="utf-8")

    rc = _run_init(monkeypatch, ["--set-json", f"{field}={bad_file}"])
    assert rc == 2
    assert "liste" in capsys.readouterr().err
    assert tmp_kit.paths["project_config"].read_bytes() == before


@pytest.mark.parametrize("field", ["budget.items", "checks.institution_aliases"])
@pytest.mark.parametrize("payload", [["a", "b"], "metin", 123, None])
def test_set_json_dict_fields_reject_non_dict(tmp_kit, monkeypatch, capsys, field, payload):
    """BUG-06: DICT_FIELDS için --set-json sözlük dışındaki tipleri reddeder."""
    _fresh_example(tmp_kit)
    before = tmp_kit.paths["project_config"].read_bytes()

    bad_file = tmp_kit.root / "not_a_dict.json"
    bad_file.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    rc = _run_init(monkeypatch, ["--set-json", f"{field}={bad_file}"])
    assert rc == 2
    assert "sözlük" in capsys.readouterr().err
    assert tmp_kit.paths["project_config"].read_bytes() == before


def test_set_json_valid_list_and_dict_succeed(tmp_kit, monkeypatch):
    _fresh_example(tmp_kit)
    kw_file = tmp_kit.root / "kw.json"
    kw_file.write_text(json.dumps(["sensör", "nem", "doğruluk"], ensure_ascii=False), encoding="utf-8")
    items_file = tmp_kit.root / "items.json"
    items_file.write_text(json.dumps({"Ulaşım": 1500}, ensure_ascii=False), encoding="utf-8")

    rc = _run_init(
        monkeypatch,
        ["--set-json", f"project.keywords={kw_file}", "--set-json", f"budget.items={items_file}"],
    )
    assert rc == 0
    data = json.loads(tmp_kit.paths["project_config"].read_text(encoding="utf-8"))
    assert data["project"]["keywords"] == ["sensör", "nem", "doğruluk"]
    assert data["budget"]["items"] == {"Ulaşım": 1500}


def test_set_json_invalid_arg_aborts_before_writing_earlier_changes(tmp_kit, monkeypatch):
    """Geçerli bir --set ardından geçersiz --set-json gelirse project.json hiç yazılmaz."""
    _fresh_example(tmp_kit)
    before = tmp_kit.paths["project_config"].read_bytes()

    bad_file = tmp_kit.root / "bad_kw.json"
    bad_file.write_text(json.dumps({"wrong": True}), encoding="utf-8")

    rc = _run_init(
        monkeypatch,
        ["--set", "project.title=Yeni Başlık", "--set-json", f"project.keywords={bad_file}"],
    )
    assert rc == 2
    assert tmp_kit.paths["project_config"].read_bytes() == before
