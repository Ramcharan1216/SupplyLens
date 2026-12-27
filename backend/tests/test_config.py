"""Configuration tests use only temporary files and dummy credentials."""
from pathlib import Path
import sys

import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings, load_settings


DUMMY_PASSWORD = "dummy-test-password"


@pytest.fixture(autouse=True)
def isolate_configuration(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Override any ambient SupplyLens variables and avoid the owner's file."""
    for name in (
        "APP_ENV",
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
        "ENV_FILE",
    ):
        monkeypatch.delenv(f"SUPPLYLENS_{name}", raising=False)
    monkeypatch.setenv("SUPPLYLENS_ENV_FILE", str(tmp_path / ".env"))


def write_dummy_file(path: Path, **overrides: str) -> None:
    values = {
        "APP_ENV": "development",
        "DB_HOST": "127.0.0.1",
        "DB_PORT": "55432",
        "DB_NAME": "supplylens_test",
        "DB_USER": "dummy_user",
        "DB_PASSWORD": DUMMY_PASSWORD,
    }
    values.update(overrides)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(f"SUPPLYLENS_{key}={value}\n" for key, value in values.items()),
        encoding="utf-8",
    )


def test_loads_valid_configuration(tmp_path: Path) -> None:
    write_dummy_file(tmp_path / ".env")

    settings = load_settings()

    assert settings.app_env == "development"
    assert settings.db_host == "127.0.0.1"
    assert settings.db_port == 55432
    assert settings.db_name == "supplylens_test"
    assert settings.db_user == "dummy_user"
    assert isinstance(settings.db_password, SecretStr)
    assert settings.db_password.get_secret_value() == DUMMY_PASSWORD


@pytest.mark.parametrize("port", ["0", "65536", "invalid"])
def test_rejects_invalid_ports(tmp_path: Path, port: str) -> None:
    write_dummy_file(tmp_path / ".env", DB_PORT=port)

    with pytest.raises(ValidationError) as error:
        load_settings()

    assert "db_port" in str(error.value)


@pytest.mark.parametrize("field", ["DB_HOST", "DB_NAME", "DB_USER"])
def test_rejects_empty_database_fields(tmp_path: Path, field: str) -> None:
    write_dummy_file(tmp_path / ".env", **{field: "   "})

    with pytest.raises(ValidationError) as error:
        load_settings()

    assert field.lower() in str(error.value)


@pytest.mark.parametrize("password", ["", "   "])
def test_rejects_empty_password(tmp_path: Path, password: str) -> None:
    write_dummy_file(tmp_path / ".env", DB_PASSWORD=password)

    with pytest.raises(ValidationError) as error:
        load_settings()

    assert "db_password" in str(error.value)
    assert DUMMY_PASSWORD not in str(error.value)


def test_rejects_unknown_environment(tmp_path: Path) -> None:
    write_dummy_file(tmp_path / ".env", APP_ENV="unknown")

    with pytest.raises(ValidationError) as error:
        load_settings()

    assert "app_env" in str(error.value)


def test_environment_values_override_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_dummy_file(tmp_path / ".env")
    monkeypatch.setenv("SUPPLYLENS_DB_PORT", "6000")
    monkeypatch.setenv("SUPPLYLENS_DB_USER", "override_user")

    settings = load_settings()

    assert settings.db_port == 6000
    assert settings.db_user == "override_user"


def test_explicit_file_override(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    alternate = tmp_path / "alternate.env"
    write_dummy_file(alternate, DB_NAME="alternate_test")
    monkeypatch.setenv("SUPPLYLENS_ENV_FILE", str(alternate))

    assert load_settings().db_name == "alternate_test"


def test_masks_sensitive_values(tmp_path: Path) -> None:
    write_dummy_file(tmp_path / ".env")
    settings = load_settings()
    assert DUMMY_PASSWORD not in repr(settings)
    assert DUMMY_PASSWORD not in str(settings)
    assert "**********" in str(settings.db_password)

    write_dummy_file(tmp_path / ".env", DB_PORT="not-a-port")
    with pytest.raises(ValidationError) as error:
        load_settings()
    assert DUMMY_PASSWORD not in str(error.value)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows default path")
def test_windows_default_uses_local_app_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    private_file = tmp_path / "SupplyLens" / "config" / ".env"
    write_dummy_file(private_file)
    monkeypatch.delenv("SUPPLYLENS_ENV_FILE")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))

    assert load_settings().db_name == "supplylens_test"


def test_empty_file_override_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUPPLYLENS_ENV_FILE", " ")

    with pytest.raises(ValueError, match="SUPPLYLENS_ENV_FILE"):
        load_settings()
