from unittest import mock

import pendulum

from api.account.domain.model import AccessSession


def test_create():
    id = "session01"
    account_id = "account01"
    ttl_seconds = 3600
    created_at = pendulum.datetime(2025, 9, 12, 10, 0, 0)
    expected_expires_at = created_at.add(seconds=ttl_seconds)

    expected = AccessSession(
        id="session01",
        account_id="account01",
        created_at=pendulum.datetime(2025, 9, 12, 10, 0, 0),
        expires_at=expected_expires_at,
    )

    with mock.patch.object(pendulum.DateTime, "utcnow", return_value=created_at):
        access_session = AccessSession.create(
            id=id,
            account_id=account_id,
            ttl_seconds=ttl_seconds,
        )

    assert access_session == expected


def test_is_expired_with_expired_session():
    created_at = pendulum.datetime(2025, 9, 12, 10, 0, 0)
    expires_at = pendulum.datetime(2025, 9, 12, 11, 0, 0)
    current_time = pendulum.datetime(2025, 9, 12, 12, 0, 0)  # After expiration

    access_session = AccessSession(
        id="session01",
        account_id="account01",
        created_at=created_at,
        expires_at=expires_at,
    )

    with mock.patch.object(pendulum.DateTime, "utcnow", return_value=current_time):
        result = access_session.is_expired

    assert result is True


def test_is_expired_with_valid_session():
    created_at = pendulum.datetime(2025, 9, 12, 10, 0, 0)
    expires_at = pendulum.datetime(2025, 9, 12, 12, 0, 0)
    current_time = pendulum.datetime(2025, 9, 12, 11, 0, 0)  # Before expiration

    access_session = AccessSession(
        id="session01",
        account_id="account01",
        created_at=created_at,
        expires_at=expires_at,
    )

    with mock.patch.object(pendulum.DateTime, "utcnow", return_value=current_time):
        result = access_session.is_expired

    assert result is False


def test_is_expired_at_exact_expiration_time():
    created_at = pendulum.datetime(2025, 9, 12, 10, 0, 0)
    expires_at = pendulum.datetime(2025, 9, 12, 11, 0, 0)
    current_time = pendulum.datetime(2025, 9, 12, 11, 0, 0)  # Exactly at expiration

    access_session = AccessSession(
        id="session01",
        account_id="account01",
        created_at=created_at,
        expires_at=expires_at,
    )

    with mock.patch.object(pendulum.DateTime, "utcnow", return_value=current_time):
        result = access_session.is_expired

    assert result is True
