import requests
import os

BASE_URL = os.getenv("SPORTSMONKS_BASE_URL", "https://api.sportmonks.com/v3/cricket")
API_KEY = os.getenv("SPORTSMONKS_API_KEY")

headers = {
    "Authorization": API_KEY
}

def get_live_matches():
    url = f"{BASE_URL}/fixtures"

    params = {
        "filter[status]": "Live,Upcoming",
        "include": "localteam,visitorteam,runs,venue,league"
    }

    response = requests.get(url, headers=headers, params=params)
    return response.json()

def get_points_table(season_id):
    url = f"{BASE_URL}/standings/seasons/{season_id}"
    response = requests.get(url, headers=headers)
    return response.json()
