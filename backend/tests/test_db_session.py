"""Session lifecycle checks with an isolated dummy engine and session."""

from unittest.mock import MagicMock, patch

import pytest

from app.db.session import get_session


def test_session_is_lazy_and_closes_without_automatic_commit() -> None:
    fake_engine = object()
    fake_session = MagicMock()

    with (
        patch("app.db.session.get_engine", return_value=fake_engine) as engine_loader,
        patch("app.db.session.Session", return_value=fake_session) as session_type,
    ):
        dependency = get_session()
        engine_loader.assert_not_called()
        session_type.assert_not_called()

        assert next(dependency) is fake_session
        engine_loader.assert_called_once_with()
        session_type.assert_called_once_with(
            bind=fake_engine, autoflush=False, expire_on_commit=False
        )

        with pytest.raises(StopIteration):
            next(dependency)

    fake_session.commit.assert_not_called()
    fake_session.rollback.assert_not_called()
    fake_session.close.assert_called_once_with()


def test_session_rolls_back_and_closes_on_failure() -> None:
    fake_session = MagicMock()
    with (
        patch("app.db.session.get_engine", return_value=object()),
        patch("app.db.session.Session", return_value=fake_session),
    ):
        dependency = get_session()
        next(dependency)

        with pytest.raises(ValueError, match="dummy failure"):
            dependency.throw(ValueError("dummy failure"))

    fake_session.rollback.assert_called_once_with()
    fake_session.close.assert_called_once_with()
    fake_session.commit.assert_not_called()
