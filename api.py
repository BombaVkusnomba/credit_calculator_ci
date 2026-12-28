import requests

API_URL = "https://www.cbr-xml-daily.ru/daily_json.js"


def fetch_rates():
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get("Valute", {})
    except Exception as e:
        print("API error:", e)
        return {}
