from unittest.mock import MagicMock

import pyodbc
import pytest

from services.expenses import database


def test_get_connection_retries_after_failure(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "mssql+pyodbc://user:password@localhost/testdb"
    )

    connection = MagicMock()
    connect = MagicMock(
        side_effect=[pyodbc.Error("Temporary failure"), connection]
    )
    sleep = MagicMock()

    monkeypatch.setattr(database.pyodbc, "connect", connect)
    monkeypatch.setattr(database.time, "sleep", sleep)

    result = database.get_connection()

    assert result is connection
    assert connect.call_count == 2
    sleep.assert_called_once_with(2)


def test_get_connection_fails_after_three_attempts(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "mssql+pyodbc://user:password@localhost/testdb"
    )

    connect = MagicMock(
        side_effect=pyodbc.Error("Database unavailable")
    )
    sleep = MagicMock()

    monkeypatch.setattr(database.pyodbc, "connect", connect)
    monkeypatch.setattr(database.time, "sleep", sleep)

    with pytest.raises(pyodbc.Error):
        database.get_connection()

    assert connect.call_count == 3
    assert [call.args[0] for call in sleep.call_args_list] == [2, 4]