"""Database connectivity checks that never open a real connection."""

from unittest.mock import MagicMock, Mock

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy.exc import SQLAlchemyError

from app import main
from app.core.config import Settings
from app.db import connection as database_connection


DUMMY_PASSWORD = "dummy-@:/?#% password"


@pytest.fixture(autouse=True)
def block_real_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep every test independent of the owner's private settings file."""
    monkeypatch.setattr(database_connection, "_engine", None)
    monkeypatch.setattr(
        database_connection,
        "load_settings",
        Mock(side_effect=AssertionError("Real settings must not load")),
    )


@pytest.fixture
def dummy_settings() -> Settings:
    return Settings(
        _env_file=None,
        app_env="test",
        db_host="example.invalid",
        db_port=55432,
        db_name="dummy_db",
        db_user="dummy_user",
        db_password=DUMMY_PASSWORD,
    )


def test_database_url_uses_psycopg_and_settings(dummy_settings: Settings) -> None:
    url = database_connection.build_database_url(dummy_settings)

    assert url.drivername == "postgresql+psycopg"
    assert url.host == "example.invalid"
    assert url.port == 55432
    assert url.database == "dummy_db"
    assert url.username == "dummy_user"
    assert url.password == DUMMY_PASSWORD
    assert DUMMY_PASSWORD not in str(url)


def test_engine_is_lazy_reused_and_disposed(
    dummy_settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    factory = Mock(return_value=MagicMock())
    load = Mock(return_value=dummy_settings)
    monkeypatch.setattr(database_connection, "create_engine", factory)
    monkeypatch.setattr(database_connection, "load_settings", load)

    first = database_connection.get_engine()
    second = database_connection.get_engine()

    assert first is second
    load.assert_called_once_with()
    factory.assert_called_once()
    kwargs = factory.call_args.kwargs
    assert kwargs["pool_pre_ping"] is True
    assert kwargs["connect_args"] == {"connect_timeout": 5}
    assert kwargs["pool_timeout"] == 5
    assert kwargs["echo"] is False
    assert kwargs["hide_parameters"] is True

    database_connection.dispose_engine()
    first.dispose.assert_called_once_with()
    assert database_connection._engine is None


def test_select_one_releases_connection(monkeypatch: pytest.MonkeyPatch) -> None:
    engine = MagicMock()
    connection = engine.connect.return_value.__enter__.return_value
    connection.execute.return_value.scalar_one.return_value = 1
    monkeypatch.setattr(database_connection, "get_engine", Mock(return_value=engine))

    assert database_connection.check_database_connection() is True

    engine.connect.assert_called_once_with()
    connection.execute.assert_called_once()
    assert str(connection.execute.call_args.args[0]) == "SELECT 1"
    engine.connect.return_value.__exit__.assert_called_once()


def test_database_health_success(monkeypatch: pytest.MonkeyPatch) -> None:
    probe = Mock(return_value=True)
    monkeypatch.setattr(main, "check_database_connection", probe)

    response = TestClient(main.app).get("/api/health/db")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}
    probe.assert_called_once_with()


def test_database_health_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "check_database_connection", Mock(return_value=False))

    response = TestClient(main.app).get("/api/health/db")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "database": "disconnected",
    }


@pytest.mark.parametrize("failure", [ValueError, SQLAlchemyError])
def test_database_health_sanitizes_failures(
    monkeypatch: pytest.MonkeyPatch, failure: type[Exception]
) -> None:
    dummy_secret = "dummy-secret-never-return"
    monkeypatch.setattr(
        main,
        "check_database_connection",
        Mock(side_effect=failure(dummy_secret)),
    )

    response = TestClient(main.app).get("/api/health/db")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "database": "disconnected",
    }
    assert dummy_secret not in response.text


def test_api_health_does_not_load_database_configuration() -> None:
    response = TestClient(main.app).get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "SupplyLens"}


def test_shutdown_disposes_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    dispose = Mock()
    monkeypatch.setattr(main, "dispose_engine", dispose)

    with TestClient(main.app) as client:
        assert client.get("/api/health").status_code == 200

    dispose.assert_called_once_with()
