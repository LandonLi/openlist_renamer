import requests
from typing import List, Dict, Optional

class TMDBClient:
    """
    Interface for interacting with TheMovieDB API.
    """

    def __init__(self, api_token: str, language: str = 'zh-CN'):
        self.api_token = api_token
        self.language = language
        self.base_url = "https://api.themoviedb.org/3"
        self.session = requests.Session()
        self.session.headers.update({
            "accept": "application/json",
            "Authorization": f"Bearer {self.api_token}"
        })

    def search_tv_show(self, query: str) -> List[Dict]:
        """
        Search for a TV show by keyword.
        Returns a list of candidates.
        """
        url = f"{self.base_url}/search/tv"
        params = {
            "query": query,
            "include_adult": "false",
            "language": self.language,
            "page": 1
        }

        try:
            response = self.session.get(url, params=params)
            
            if response.status_code != 200:
                return []

            data = response.json()
            # TMDB returns results in 'results' key
            return data.get("results", [])
        except Exception:
            return []

    def get_season_details(self, tv_id: int, season_number: int) -> Dict:
        """
        Get detailed episode list for a specific season.
        """
        url = f"{self.base_url}/tv/{tv_id}/season/{season_number}"
        params = {
            "language": self.language
        }

        try:
            response = self.session.get(url, params=params)
            return response.json()
        except Exception:
            return {}
