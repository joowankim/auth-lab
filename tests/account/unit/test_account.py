from unittest import mock

import pendulum

from api.account.domain.model import Account


def test_newbie(base_account: Account):
    id = "test01"
    email = "test@test.com"
    plain_password = "plain-password"
    created_at = pendulum.datetime(2025, 9, 10, 10, 0, 0)
    expected = base_account.model_copy(
        update=dict(
            id="test01",
            email="test@test.com",
            hashed_password="hashed-password",
            created_at=pendulum.datetime(2025, 9, 10, 10, 0, 0),
        ),
    )

    with mock.patch.object(pendulum.DateTime, "utcnow", return_value=created_at):
        with mock.patch("api.security.hash_password", return_value="hashed-password"):
            account = Account.newbie(
                id=id,
                email=email,
                plain_password=plain_password,
            )

    assert account == expected


def test_verify_password_with_correct_password(base_account: Account):
    plain_password = "plain-password"
    with mock.patch("api.security.verify_password", return_value=True):
        result = base_account.verify_password(plain_password)

    assert result is True


def test_verify_password_with_incorrect_password(base_account: Account):
    plain_password = "wrong-password"
    with mock.patch("api.security.verify_password", return_value=False):
        result = base_account.verify_password(plain_password)

    assert result is False
