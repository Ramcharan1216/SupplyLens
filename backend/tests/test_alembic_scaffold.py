"""Migration scaffold checks. No revision is generated or database opened."""

from pathlib import Path

import pytest


BACKEND_ROOT = Path(__file__).resolve().parents[1]


def test_migration_scaffold_has_no_revisions_or_credentials() -> None:
    ini_file = BACKEND_ROOT / "alembic.ini"
    versions = BACKEND_ROOT / "alembic" / "versions"

    assert ini_file.is_file()
    assert (BACKEND_ROOT / "alembic" / "env.py").is_file()
    assert (BACKEND_ROOT / "alembic" / "script.py.mako").is_file()
    assert (versions / ".gitkeep").is_file()
    assert list(versions.glob("*.py")) == []
    assert "sqlalchemy.url" not in ini_file.read_text(encoding="utf-8").lower()


def test_alembic_discovers_empty_revision_history() -> None:
    pytest.importorskip("alembic.config")
    from alembic.config import Config
    from alembic.script import ScriptDirectory

    config = Config(str(BACKEND_ROOT / "alembic.ini"))
    script = ScriptDirectory.from_config(config)

    assert Path(script.dir).resolve() == (BACKEND_ROOT / "alembic").resolve()
    assert script.get_heads() == []
    assert not script.get_revisions("heads")

