import pytest
from unittest.mock import patch, MagicMock
from main import CurrencyConverterApp


@pytest.fixture
def app():
    # создаём объект без вызова __init__, чтобы не поднимать реальное окно Tk
    a = object.__new__(CurrencyConverterApp)
    a.loan_var = MagicMock()
    a.loan_time_var = MagicMock()
    a.annual_interest_var = MagicMock()
    a.target_var = MagicMock()
    a.monthly_label = MagicMock()
    a.loan_sum_label = MagicMock()
    a.interest_label = MagicMock()
    a.result_label = MagicMock()
    a.log_text = MagicMock()
    return a


def test_calculate_loan_success(app):
    app.loan_var.get.return_value = "100000"
    app.loan_time_var.get.return_value = "12"
    app.annual_interest_var.get.return_value = "15"
    app.calculate_loan()
    assert app.monthly_label.config.called


def test_calculate_loan_invalid_loan_amount(app):
    app.loan_var.get.return_value = "-10"
    app.loan_time_var.get.return_value = "12"
    app.annual_interest_var.get.return_value = "15"
    app.calculate_loan()
    assert app.log_text.insert.called


def test_convert_success(app):
    app.target_var.get.return_value = "USD"
    app.monthly_label.cget.return_value = "Ежемесячный платёж: 100.00 RUB"
    with patch("main.get_saved_rate", return_value=80.0):
        app.convert()
        assert app.result_label.config.called


def test_convert_none_rate(app):
    app.target_var.get.return_value = "USD"
    with patch("main.get_saved_rate", return_value=None):
        app.convert()
        assert app.log_text.insert.called


def test_convert_exception(app):
    app.target_var.get.return_value = "USD"
    app.monthly_label.cget.side_effect = Exception("boom")
    with patch("main.get_saved_rate", return_value=80.0):
        app.convert()
        assert app.log_text.insert.called


def test_update_db_success(app):
    with patch("main.fetch_rates", return_value={"USD": {"Value": 80.0}}), \
         patch("main.save_rate") as mock_save:
        app.update_db()
        assert mock_save.called


def test_update_db_empty_rates(app):
    with patch("main.fetch_rates", return_value={}):
        app.update_db()
        assert app.log_text.insert.called
