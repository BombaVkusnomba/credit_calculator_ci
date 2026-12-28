from unittest.mock import patch, MagicMock
import requests
import api


def test_fetch_rates_success():
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"Valute": {"USD": {"Value": 1.0}}}
    with patch("api.requests.get", return_value=mock_resp):
        assert api.fetch_rates() == {"USD": {"Value": 1.0}}


def test_fetch_rates_success_without_success_field():
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"Valute": {"USD": {"Value": 1.0}}}
    with patch("api.requests.get", return_value=mock_resp):
        assert api.fetch_rates() == {"USD": {"Value": 1.0}}


def test_fetch_rates_http_error():
    with patch("api.requests.get", side_effect=requests.HTTPError("http")):
        assert api.fetch_rates() == {}


def test_fetch_rates_connection_error():
    with patch("api.requests.get", side_effect=requests.ConnectionError("conn")):
        assert api.fetch_rates() == {}


def test_fetch_rates_timeout_error():
    with patch("api.requests.get", side_effect=requests.Timeout("timeout")):
        assert api.fetch_rates() == {}


def test_fetch_rates_empty_value():
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"Valute": {}}
    with patch("api.requests.get", return_value=mock_resp):
        assert api.fetch_rates() == {}


def test_fetch_rates_malformed_json():
    mock_resp = MagicMock()
    mock_resp.json.side_effect = ValueError("bad json")
    with patch("api.requests.get", return_value=mock_resp):
        assert api.fetch_rates() == {}


def test_fetch_rates_ssl_error():
    with patch("api.requests.get", side_effect=requests.exceptions.SSLError("ssl")):
        assert api.fetch_rates() == {}
