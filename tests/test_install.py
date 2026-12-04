"""Test MBROLA install functions."""

import hashlib
from pathlib import Path

import pytest

from src.pymbrola import install
from src.pymbrola import mbrola as mb

test_lang = ["it4", "es3", "fr4"]


def _hash_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(root: Path, with_content: bool = False) -> dict:
    root = Path(root)
    state = {}
    for p in sorted(root.rglob("*"), key=lambda p: p.as_posix()):
        if not p.is_file():
            continue
        st = p.stat()
        entry = (st.st_size, st.st_mtime_ns, st.st_ino)
        if with_content:
            entry = entry + (_hash_file(p),)
        state[p.relative_to(root).as_posix()] = entry
    return state


class TestMBROLAInstall:
    def test_install_mbrola(self, mb_path):
        install.install_mbrola(mb_path)
        mb.set_mbrola_path(mb_path)


class TestDownloadVoices:
    @pytest.mark.parametrize("test_lang", test_lang)
    def test_install_voices(self, mb_fix, mb_voices_path, test_lang):

        install.install_voice(voice=test_lang, path=mb_voices_path, overwrite=True)
        voices = [p.name for p in mb_voices_path.glob("*")]

        assert mb_voices_path.exists()
        assert mb_voices_path.is_dir()

        assert test_lang in voices
        p = mb_voices_path / test_lang
        assert p.exists()
        assert p.is_dir()
        assert len(list(p.glob("*")))

    @pytest.mark.parametrize("test_lang", test_lang)
    def test_install_voices_input_yes(
        self, mb_voices_path, monkeypatch, mb_fix, test_lang
    ):
        monkeypatch.setattr("builtins.input", lambda _: "y")

        install.install_voice(voice=test_lang, path=mb_voices_path)
        voices = [p.name for p in mb_voices_path.glob("*")]

        assert mb_voices_path.exists()
        assert mb_voices_path.is_dir()

        assert test_lang in voices
        p = mb_voices_path / test_lang
        assert p.exists()
        assert p.is_dir()
        assert len(list(p.glob("*")))

    @pytest.mark.parametrize("test_lang", test_lang)
    def test_install_voices_input_no(self, mb_voices_path, monkeypatch, test_lang):
        monkeypatch.setattr("builtins.input", lambda _: "n")

        install.install_voice(voice=test_lang, path=mb_voices_path, overwrite=True)

        voices = [p.name for p in mb_voices_path.glob("*")]
        p = mb_voices_path / test_lang

        before = snapshot(mb_voices_path / test_lang, with_content=True)
        install.install_voice(voice=test_lang, path=mb_voices_path)

        assert test_lang in voices

        assert mb_voices_path.exists()
        assert mb_voices_path.is_dir()
        assert p.exists()
        assert p.is_dir()
        assert len(list(p.glob("*")))

        after = snapshot(p, with_content=True)
        assert before == after

    @pytest.mark.parametrize("test_lang", test_lang)
    def test_install_voices_overwrite_true(self, mb_voices_path, test_lang):
        install.install_voice(voice=test_lang, path=mb_voices_path, overwrite=True)

        voices = [p.name for p in mb_voices_path.glob("*")]
        p = mb_voices_path / test_lang

        before = snapshot(mb_voices_path / test_lang, with_content=True)
        install.install_voice(voice=test_lang, path=mb_voices_path, overwrite=True)

        assert test_lang in voices

        assert mb_voices_path.exists()
        assert mb_voices_path.is_dir()
        assert p.exists()
        assert p.is_dir()
        assert len(list(p.glob("*")))

        after = snapshot(p, with_content=True)
        assert before != after

    @pytest.mark.parametrize("test_lang", test_lang)
    def test_install_voices_overwrite_false(self, mb_voices_path, test_lang):
        install.install_voice(voice=test_lang, path=mb_voices_path, overwrite=True)

        voices = [p.name for p in mb_voices_path.glob("*")]
        p = mb_voices_path / test_lang

        before = snapshot(mb_voices_path / test_lang, with_content=True)
        install.install_voice(voice=test_lang, path=mb_voices_path, overwrite=False)

        assert test_lang in voices

        assert mb_voices_path.exists()
        assert mb_voices_path.is_dir()
        assert p.exists()
        assert p.is_dir()
        assert len(list(p.glob("*")))

        after = snapshot(p, with_content=True)
        assert before == after
