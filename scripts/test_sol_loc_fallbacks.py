"""Regression tests for SOL fallback generation and localization validation."""

import codecs
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

import gen_sol_chain as chain
import gen_sol_loc_fallbacks as fallback
import validate

ROOT = Path(__file__).resolve().parents[1]
COUNTS = {
    "stable": 17,
    "sol_standalone": 14,
    "sol_pp_compatibility_submod": 2,
    "sol_mnt_compatibility_submod": 1,
    "sol_jtg_compatibility_submod": 2,
}
LANGUAGES = (
    "braz_por", "french", "german", "japanese", "korean",
    "polish", "russian", "spanish", "turkish",
)


def test_workspace_check():
    assert set(chain.TARGET_NAMES) == set(COUNTS)
    assert set(fallback.LANGUAGES) == set(LANGUAGES)
    assert sum(COUNTS.values()) * len(LANGUAGES) == 324
    assert fallback.main(["--target", "all", "--check"]) == 0


@pytest.mark.parametrize("target", COUNTS)
@pytest.mark.parametrize("lang", LANGUAGES)
def test_workspace_parity(target, lang):
    root = ROOT / "src" / target / "main_menu/localization"
    sources = list((root / "english").rglob("*_l_english.yml"))
    assert len(sources) == COUNTS[target]
    directory = root / lang
    assert directory.is_dir()
    expected = {
        directory / (source.name.removesuffix("_l_english.yml") + f"_l_{lang}.yml"): source
        for source in sources
    }
    assert len(expected) == len(sources)
    assert set(directory.rglob("*.yml")) == set(expected)
    for path, source in expected.items():
        data = path.read_bytes()
        assert data.startswith(b"\xef\xbb\xbf")
        original = source.read_bytes().decode("utf-8-sig")
        header = re.search(r"(?m)^[ \t]*(l_english:)[ \t]*\r?$", original)
        assert header
        # Comparing the complete text also checks all values, comments and line breaks.
        assert data[3:].decode() == (
            original[:header.start(1)] + f"l_{lang}:" + original[header.end(1):]
        )


@pytest.fixture
def localization(tmp_path, monkeypatch):
    monkeypatch.setattr(fallback, "REPO_ROOT", tmp_path)
    root = tmp_path / "src/stable/main_menu/localization"
    source = root / "english/sub/test_l_english.yml"
    source.parent.mkdir(parents=True)
    source.write_bytes(codecs.BOM_UTF8 + b'# l_english:\r\n\n  l_english: \r\n key.1:0 "l_english:"')
    return root


def test_flat_output_and_no_native_writes(localization):
    chinese = localization / "simp_chinese/test_l_simp_chinese.yml"
    chinese.parent.mkdir()
    chinese.write_bytes(codecs.BOM_UTF8 + b"l_simp_chinese:\n")
    originals = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in localization.rglob("*.yml")}
    assert fallback.main(["--target", "stable"]) == 0
    for path, snapshot in originals.items():
        assert (path.read_bytes(), path.stat().st_mtime_ns) == snapshot
    data = (localization / "french/test_l_french.yml").read_bytes()
    assert data == codecs.BOM_UTF8 + b'# l_english:\r\n\n  l_french: \r\n key.1:0 "l_english:"'


@pytest.mark.parametrize("problem", ["missing", "stale", "value", "bom", "header"])
def test_check_rejects_drift_without_repair(localization, problem):
    args = ["--target", "stable"]
    assert fallback.main(args) == 0
    path = localization / "french/test_l_french.yml"
    current = path.read_bytes()
    stale = localization / "french/replace/old_l_french.yml"
    if problem == "missing":
        path.unlink()
    elif problem == "stale":
        stale.parent.mkdir()
        stale.write_bytes(current)
    elif problem == "value":
        path.write_bytes(current.replace(b' "l_english:"', b' "changed"'))
    elif problem == "bom":
        path.write_bytes(current[3:])
    else:
        path.write_bytes(current.replace(b"l_french:", b"l_german:"))

    def snapshot():
        return {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in localization.rglob("*.yml")}

    before = snapshot()
    assert fallback.main(args + ["--check"]) == 1
    assert snapshot() == before
    assert fallback.main(args) == 0
    assert not stale.exists()
    assert path.read_bytes() == current
    assert fallback.main(args + ["--check"]) == 0


@pytest.mark.parametrize("content", [b"# comment\n", b'l_french:\n key: "l_english:"', b' key: "bad"\nl_english:'])
def test_bad_source_prevents_writes(localization, content):
    (localization / "english/bad_l_english.yml").write_bytes(content)
    assert fallback.main(["--target", "stable"]) == 1
    assert not (localization / "french").exists()


def test_reject_colliding_source_names(localization):
    (localization / "english/test_l_english.yml").write_bytes(b"l_english:\n")
    assert fallback.main(["--target", "stable"]) == 1
    assert not (localization / "french").exists()


@pytest.mark.parametrize("check", [False, True])
@pytest.mark.parametrize("target", [*COUNTS, "all"])
def test_chain_runs_fallbacks_last(monkeypatch, check, target):
    calls = []
    flags = ["--check"] if check else []
    monkeypatch.setattr(chain, "_run", calls.append)
    monkeypatch.setattr(sys, "argv", ["chain", "--target", target, "--skip-version", *flags])
    chain.main()
    assert calls[-1] == ["scripts/gen_sol_loc_fallbacks.py", "--target", target, *flags]


def test_validator_language_and_target_boundaries(localization, tmp_path, monkeypatch):
    monkeypatch.setattr(validate, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(validate, "issues", [])
    assert fallback.main(["--target", "stable"]) == 0
    french = localization / "french/test_l_french.yml"
    other = tmp_path / "src/other/main_menu/localization/french/test_l_french.yml"
    other.parent.mkdir(parents=True)
    other.write_bytes(french.read_bytes())
    validate.check_localization_files(list(tmp_path.rglob("*.yml")))
    assert not validate.issues

    # Even if only the new file changed, check against the unchanged sibling.
    duplicate = french.with_name("extra_l_french.yml")
    duplicate.write_bytes(french.read_bytes() + b'\n extra: "A"\n extra: "B"')
    validate.check_localization_files([duplicate])
    assert len(validate.issues) == 2
    assert "Duplicate key 'key.1'" in validate.issues[0]
    assert "Duplicate key 'extra'" in validate.issues[1]


@pytest.mark.parametrize("lang", LANGUAGES)
def test_validator_requires_bom_and_matching_header(localization, tmp_path, monkeypatch, lang):
    monkeypatch.setattr(validate, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(validate, "issues", [])
    path = localization / lang / f"bad_l_{lang}.yml"
    path.parent.mkdir()
    path.write_bytes(b"# comment\n\nl_english:\n")
    validate.check_localization_files([path])
    assert len(validate.issues) == 2
    assert "Missing UTF-8 BOM" in validate.issues[0]
    assert f"l_{lang}:" in validate.issues[1]
