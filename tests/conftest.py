from pathlib import Path

import pytest

from src.pymbrola import mbrola as mb


@pytest.fixture(scope="session", autouse=True)
def mb_fix():
    return mb.MBROLA(["k", "a", "f", "f", "E1"], 100, 200, (1, 1))


@pytest.fixture(scope="session", autouse=True)
def mb_path(tmpdir_factory):
    return Path(tmpdir_factory.mktemp(".mbrola"))


@pytest.fixture(scope="session", autouse=True)
def mb_voices_path(mb_path):
    voices_path = Path(mb_path) / "Voices"
    voices_path.mkdir(exist_ok=True, parents=True)
    return Path(voices_path)
