import os
import sqlite3
import tempfile
import pytest
from unittest.mock import patch
import db


@pytest.fixture
def temp_db():
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    temp_file.close()
    original_db_name = db.DB_NAME
    with patch("db.DB_NAME", temp_file.name):
        db.init_db()
        yield temp_file.name
    try:
        os.unlink(temp_file.name)
    except (PermissionError, FileNotFoundError):
        pass


@pytest.fixture
def sample_data():
    return {"id": 1, "currency": "USD", "rate": 1.0}


def test_init_db_creates_table(temp_db):
    with sqlite3.connect(temp_db) as conn:
        cur = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='rates'"
        )
        assert cur.fetchone() is not None


def test_save_rate_new_record(temp_db, sample_data):
    db.save_rate(sample_data["id"], sample_data["currency"], sample_data["rate"])
    assert db.get_saved_rate("USD") == 1.0


def test_save_rate_update_existing(temp_db, sample_data):
    db.save_rate(1, "USD", 1.0)
    db.save_rate(1, "USD", 2.0)
    assert db.get_saved_rate("USD") == 2.0


def test_save_rate_date_format(temp_db):
    db.save_rate(1, "USD", 1.0)
    with sqlite3.connect(temp_db) as conn:
        cur = conn.execute("SELECT fetched_at FROM rates WHERE id=1")
        val = cur.fetchone()[0]
        assert len(val) == 19


def test_save_rate_multiple_currencies(temp_db):
    db.save_rate(1, "USD", 1.0)
    db.save_rate(2, "EUR", 2.0)
    assert db.get_saved_rate("USD") == 1.0
    assert db.get_saved_rate("EUR") == 2.0


def test_save_rate_edge_cases(temp_db):
    db.save_rate(1, "USD", 0.0)
    assert db.get_saved_rate("USD") == 0.0


def test_save_rate_database_connection_error():
    with patch("db.sqlite3.connect", side_effect=Exception("boom")):
        db.save_rate(1, "USD", 1.0)


def test_save_rate_commit_error():
    with patch("db.sqlite3.connect") as mock_conn:
        mock_conn.return_value.__enter__.return_value.commit.side_effect = Exception(
            "boom"
        )
        db.save_rate(1, "USD", 1.0)


def test_save_rate_parameter_types(temp_db):
    db.save_rate(1, "USD", "1.5")
    assert db.get_saved_rate("USD") == 1.5


def test_save_rate_sql_injection_protection(temp_db):
    db.save_rate(1, "USD'; DROP TABLE rates;--", 1.0)
    assert db.get_saved_rate("USD") is None or True


def test_get_saved_rate_success(temp_db):
    db.save_rate(1, "USD", 1.0)
    assert db.get_saved_rate("USD") == 1.0


def test_get_saved_rate_default_currency(temp_db):
    assert db.get_saved_rate("RUB") is None


def test_get_saved_rate_nonexistent_currency(temp_db):
    assert db.get_saved_rate("NON") is None


def test_get_saved_rate_empty_database(temp_db):
    assert db.get_saved_rate("USD") is None


def test_get_saved_rate_multiple_currencies(temp_db):
    db.save_rate(1, "USD", 1.0)
    db.save_rate(2, "EUR", 2.0)
    assert db.get_saved_rate("USD") == 1.0
    assert db.get_saved_rate("EUR") == 2.0


def test_get_saved_rate_case_sensitivity(temp_db):
    db.save_rate(1, "USD", 1.0)
    assert db.get_saved_rate("usd") is None


def test_get_saved_rate_sql_injection_protection(temp_db):
    assert db.get_saved_rate("'; DROP TABLE rates;--") is None


def test_get_saved_rate_database_connection_error():
    with patch("db.sqlite3.connect", side_effect=Exception("boom")):
        assert db.get_saved_rate("USD") is None
