# Backend/config.py
# Central configuration for IPL Prediction backend

import os
from dotenv import load_dotenv

load_dotenv(override=True)


class Config:
    """Central configuration for backend."""
    
    # ====================== API KEYS ======================
    SPORTSMONK_API_KEY = os.getenv("SPORTSMONK_API_KEY", "").strip()
    CRICKET_API_KEY = os.getenv("CRICKET_API_KEY", "").strip()
    WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "").strip()
    
    # ====================== API ENDPOINTS ======================
    SPORTSMONK_BASE_URL = "https://api.sportsmonk.com/v1"
    WEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5"
    CRICBUZZ_BASE = "https://free-cricbuzz-cricket-api.p.rapidapi.com"
    CRICBUZZ_HOST = "free-cricbuzz-cricket-api.p.rapidapi.com"
    
    # SportsMonk endpoints mapping
    SPORTSMONK_ENDPOINTS = {
        "live_matches": "/cricket/matches?include=teams,venue&sort=-started_at&filter[format_id]=2",
        "upcoming_matches": "/cricket/matches?include=teams,venue&filter[status_id]=4,5&sort=starts_at",
        "completed_matches": "/cricket/matches?include=teams,venue&filter[status_id]=1&sort=-ends_at",
        "points_table": "/cricket/leaderboards?include=team",
        "player_stats": "/cricket/players/{player_id}?include=statistics",
    }
    
    # ====================== POLLING INTERVALS (seconds) ======================
    POLL_LIVE_MATCHES = 5
    POLL_UPCOMING_MATCHES = 30
    POLL_STANDINGS = 60
    POLL_WEATHER = 900
    POLL_PLAYER_STATS = 3600
    
    # ====================== CACHE TTLs (seconds) ======================
    CACHE_TTL_STANDINGS = 60
    CACHE_TTL_WEATHER = 900
    CACHE_TTL_PLAYERS = 86400
    CACHE_TTL_MATCHES = 5
    
    # ====================== FLAGS ======================
    USE_FALLBACK = os.getenv("USE_FALLBACK", "true").lower() in ("1", "true", "yes")
    ENV = os.getenv("FASTAPI_ENV", "development")
    
    # ====================== MODELS & DATA ======================
    MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")
    DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
    
    # ====================== LOGGING ======================
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")


# Create single instance for easy importing
config = Config()
