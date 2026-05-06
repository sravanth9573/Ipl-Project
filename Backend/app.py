# Backend/app.py
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import numpy as np
import pandas as pd
import requests
import os
import logging
from typing import Optional, List, Dict
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

app = FastAPI(title="CrickPredict - IPL 2026", version="1.0")

# CORS for React
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    return {
        "status": "error",
        "message": str(exc),
        "type": type(exc).__name__
    }

# ====================== CONFIG ======================
CRICKET_API_KEY = os.getenv("CRICKET_API_KEY")
CRICKET_BASE_URL = "https://api.cricapi.com/v1"

MODEL_DIR = os.path.join(os.path.dirname(__file__),"model")

# Load ML Model & Data
try:
    clf_pre = joblib.load(os.path.join(MODEL_DIR, "ipl_clf_pre.pkl"))
    sc_pre = joblib.load(os.path.join(MODEL_DIR, "ipl_scaler_pre.pkl"))
    le_team = joblib.load(os.path.join(MODEL_DIR, "ipl_le_team.pkl"))
    le_venue = joblib.load(os.path.join(MODEL_DIR, "ipl_le_venue.pkl"))
    win_rate_map = joblib.load(os.path.join(MODEL_DIR, "ipl_win_rate.pkl"))
    season_wr = joblib.load(os.path.join(MODEL_DIR, "ipl_season_wr.pkl"))
    venue_wr = joblib.load(os.path.join(MODEL_DIR, "ipl_venue_wr.pkl"))
    matches_df = joblib.load(os.path.join(MODEL_DIR, "ipl_matches_processed.pkl"))
    
    print("ML Model + Data Loaded Successfully!")
except Exception as e:
    print(f" Model loading error: {e}")

# ====================== PYDANTIC MODELS ======================
class PredictRequest(BaseModel):
    team_a: str
    team_b: str
    venue: str
    format: Optional[str] = "T20"
    toss_winner: Optional[str] = None
    toss_decision: str = "bat"
    is_day_night: bool = True

# ====================== HELPER FUNCTIONS ======================
def call_cricket_api(endpoint: str, params: dict = None):
    if not CRICKET_API_KEY:
        return {"status": "error", "message": "API key not configured"}
    try:
        url = f"{CRICKET_BASE_URL}/{endpoint}"
        resp = requests.get(url, params={"apikey": CRICKET_API_KEY, **(params or {})}, timeout=10)
        return resp.json()
    except Exception as e:
        logger.warning(f"External cricket API failed: {e}")
        return {"status": "error", "message": "External API failed"}

def normalize_external_match(match: dict) -> Optional[dict]:
    teams = match.get("teams") or []
    team1 = teams[0] if len(teams) > 0 else match.get("team1") or "TBD"
    team2 = teams[1] if len(teams) > 1 else match.get("team2") or "TBD"
    status_text = str(match.get("status") or "").lower()
    match_started = bool(match.get("matchStarted"))
    match_ended = bool(match.get("matchEnded"))

    if match_ended or "won" in status_text or "no result" in status_text:
        status = "completed"
    elif match_started or "live" in status_text:
        status = "live"
    else:
        status = "upcoming"

    return {
        "id": str(match.get("id") or match.get("unique_id") or f"{team1}-{team2}-{match.get('dateTimeGMT', '')}"),
        "team1": team1,
        "team2": team2,
        "date": str(match.get("dateTimeGMT") or match.get("date") or ""),
        "venue": match.get("venue") or "TBD",
        "status": status,
        "winner": match.get("winner") or None
    }

def get_external_matches(limit: int = 20) -> List[dict]:
    payload = call_cricket_api("currentMatches", {"offset": 0})
    if payload.get("status") == "error":
        return []

    data = payload.get("data")
    if not isinstance(data, list):
        return []

    ipl_matches = []
    for match in data:
        series = match.get("series") or match.get("seriesName") or ""
        name = f"{match.get('name') or ''} {series}".lower()
        if "ipl" in name or "indian premier league" in name:
            normalized = normalize_external_match(match)
            if normalized:
                ipl_matches.append(normalized)

    return ipl_matches[:limit]

# ====================== TEAM NAME NORMALISATION ======================
# matches_df may store older/alternate spellings. This map converts any
# known variant → the canonical name used throughout IPL_SQUAD.
_TEAM_ALIASES: Dict[str, str] = {
    # RCB variants
    "royal challengers bangalore":  "Royal Challengers Bengaluru",
    "royal challengers bengalore":  "Royal Challengers Bengaluru",
    "royal challengers bengaluru":  "Royal Challengers Bengaluru",
    # add more here if matches_df uses other old names
    "rising pune supergiants":      "Rising Pune Supergiants",
    "rising pune supergiant":       "Rising Pune Supergiants",
    "delhi daredevils":             "Delhi Capitals",
    "kings xi punjab":              "Punjab Kings",
    "deccan chargers":              "Deccan Chargers",
}

def canonical_team(name: str) -> str:
    """Return the canonical squad name for any known alias, else return as-is."""
    return _TEAM_ALIASES.get(str(name).strip().lower(), str(name).strip())

# ====================== ROUTES ======================
@app.get("/")
async def home():
    return {
        "status": "success",
        "message": "CrickPredict IPL 2026 API is Live 🚀",
        "teams": sorted(set(matches_df['team1'].dropna().unique()) | set(matches_df['team2'].dropna().unique())),
        "matches": [],
        "venues": [],
        "players": []
    }

@app.get("/teams")
async def get_teams():
    try:
        raw_teams = sorted(set(matches_df['team1'].dropna().unique()) |
                           set(matches_df['team2'].dropna().unique()))
        # Deduplicate after canonicalising (e.g. "Royal Challengers Bangalore"
        # and "Royal Challengers Bengaluru" collapse to one entry)
        seen: set = set()
        team_list = []
        for t in raw_teams:
            if not isinstance(t, str):
                continue
            canon = canonical_team(t)
            if canon in seen:
                continue
            seen.add(canon)
            team_list.append({"id": canon, "name": canon, "city": canon})
        team_list.sort(key=lambda x: x["name"])
        return {"teams": team_list}
    except Exception as e:
        return {"teams": [], "error": str(e)}

@app.get("/venues")
async def get_venues():
    try:
        venues = sorted(matches_df['venue'].dropna().unique())
        venue_list = [{"id": v, "name": v, "city": v, "capacity": 50000} for v in venues if isinstance(v, str)]
        return {"venues": venue_list}
    except Exception as e:
        return {"venues": [], "error": str(e)}

@app.get("/matches")
async def get_matches(type: str = "all", limit: int = 20):
    """type: all, upcoming, live, completed"""
    try:
        external_matches = get_external_matches(limit)
        if external_matches:
            if type != "all":
                external_matches = [m for m in external_matches if m["status"] == type]
            return {"matches": external_matches[:limit], "source": "external"}

        df = matches_df.sort_values('date', ascending=False).head(limit)
        matches_list = []
        for _, row in df.iterrows():
            matches_list.append({
                "id": str(row.get('match_id', 0)),
                "team1": row.get('team1', 'TBD'),
                "team2": row.get('team2', 'TBD'),
                "date": str(row.get('date', '')),
                "venue": row.get('venue', 'TBD'),
                "status": row.get('status', 'completed'),
                "winner": row.get('winner', None)
            })
        if type != "all":
            matches_list = [m for m in matches_list if m["status"] == type]
        return {"matches": matches_list[:limit], "source": "local"}
    except Exception as e:
        return {"matches": [], "error": str(e)}

@app.get("/points-table")
async def get_points_table(season: int = 2026):
    try:
        df = matches_df[matches_df['season'] == season].copy() if 'season' in matches_df.columns else matches_df.copy()
        
        if len(df) == 0:
            df = matches_df.copy()
        
        # Local points calculation
        points = {}
        for _, row in df.iterrows():
            winner = row.get('winner')
            team1 = row.get('team1')
            team2 = row.get('team2')
            
            if pd.isna(winner) or not isinstance(team1, str) or not isinstance(team2, str):
                continue
            
            for team in [team1, team2]:
                if team not in points:
                    points[team] = {"played": 0, "won": 0, "points": 0, "nrr": round(np.random.uniform(-0.5, 1.0), 3)}
                points[team]["played"] += 1
            
            if winner in points:
                points[winner]["won"] += 1
                points[winner]["points"] += 2

        standings = [
            {
                "teamId": team,
                "teamName": team,
                "played": stats["played"],
                "won": stats["won"],
                "lost": stats["played"] - stats["won"],
                "points": stats["points"],
                "nrr": stats["nrr"]
            }
            for i, (team, stats) in enumerate(sorted(points.items(), key=lambda x: (-x[1]["points"], -x[1]["nrr"])))
        ]
        return {"season": season, "standings": standings}
    except Exception as e:
        return {"season": season, "standings": [], "error": str(e)}

# ====================== AI PREDICTION ======================
@app.post("/predict")
async def predict_match(request: PredictRequest):
    try:
        # Validate inputs
        if not request.team_a or not request.team_b or not request.venue:
            raise ValueError("team_a, team_b, and venue are required")
        
        toss_winner = request.toss_winner or request.team_a
        toss_winner_is_t1 = 1 if toss_winner == request.team_a else 0
        bat_first = 1 if str(request.toss_decision).lower() == "bat" else 0

        # ================== SAFER ENCODING ==================
        def safe_transform(label_encoder, value, default=0):
            try:
                if value in label_encoder.classes_:
                    return int(label_encoder.transform([value])[0])
                else:
                    logger.warning(f"Unknown label: {value}")
                    return default
            except Exception as e:
                logger.error(f"Encoding error for {value}: {e}")
                return default

        t1_enc = safe_transform(le_team, request.team_a)
        t2_enc = safe_transform(le_team, request.team_b)
        v_enc  = safe_transform(le_venue, request.venue)

        # Get win rates safely
        t1_wr = win_rate_map.get(request.team_a, 0.5)
        t2_wr = win_rate_map.get(request.team_b, 0.5)
        h2h = 0.5

        t1_swr = season_wr.get((2026, request.team_a), t1_wr)
        t2_swr = season_wr.get((2026, request.team_b), t2_wr)
        t1_vwr = venue_wr.get((request.venue, request.team_a), t1_wr)
        t2_vwr = venue_wr.get((request.venue, request.team_b), t2_wr)

        # Create feature row
        row = np.array([[t1_enc, t2_enc, v_enc, toss_winner_is_t1, bat_first,
                         int(request.is_day_night), t1_wr, t2_wr, h2h,
                         t1_swr, t2_swr, t1_vwr, t2_vwr]])

        # Predict
        scaled_row = sc_pre.transform(row)
        proba = clf_pre.predict_proba(scaled_row)[0]

        t1_prob = float(proba[1])   # Probability Team A wins
        t2_prob = float(proba[0])

        winner = request.team_a if t1_prob > t2_prob else request.team_b
        confidence = max(t1_prob, t2_prob) * 100

        return {
            "status": "success",
            "winner": winner,
            "prob_a": round(t1_prob, 4),
            "prob_b": round(t2_prob, 4),
            "confidence": round(confidence, 1),
            "factors": [
                {"label": "Team A win rate", "weight": round(t1_wr, 3)},
                {"label": "Team B win rate", "weight": round(t2_wr, 3)},
                {"label": "Venue advantage", "weight": round((t1_vwr + t2_vwr) / 2, 3)}
            ],
            "message": "AI Prediction by Logistic Regression Model"
        }

    except Exception as e:
        logger.error(f"Prediction error: {str(e)}", exc_info=True)
        return {
            "status": "error",
            "message": str(e),
            "predicted_winner": "Error",
            "confidence": 0
        }

# =====================================================================
# PASTE THIS ENTIRE BLOCK into app.py
# DELETE from `IPL_PLAYERS = [` down to end of old get_player()
# then paste this just above:  if __name__ == "__main__":
# =====================================================================

import threading
import time

# ── Full IPL 2026 Squads (name is used to search cricapi live) ────────────────
# Format: (display_name, team, role)
IPL_SQUAD = [
    # ── Mumbai Indians (15) ──────────────────────────────────────────
    ("Rohit Sharma",         "Mumbai Indians", "Batsman"),
    ("Jasprit Bumrah",       "Mumbai Indians", "Bowler"),
    ("Suryakumar Yadav",     "Mumbai Indians", "Batsman"),
    ("Hardik Pandya",        "Mumbai Indians", "All-rounder"),
    ("Tilak Varma",          "Mumbai Indians", "Batsman"),
    ("Ishan Kishan",         "Mumbai Indians", "Wicket-keeper"),
    ("Tim David",            "Mumbai Indians", "Batsman"),
    ("Piyush Chawla",        "Mumbai Indians", "Bowler"),
    ("Shreyas Gopal",        "Mumbai Indians", "Bowler"),
    ("Arjun Tendulkar",      "Mumbai Indians", "Bowler"),
    ("Dewald Brevis",        "Mumbai Indians", "Batsman"),
    ("Romario Shepherd",     "Mumbai Indians", "All-rounder"),
    ("Naman Dhir",           "Mumbai Indians", "All-rounder"),
    ("Akash Madhwal",        "Mumbai Indians", "Bowler"),
    ("Nehal Wadhera",        "Mumbai Indians", "Batsman"),

    # ── Chennai Super Kings (15) ─────────────────────────────────────
    ("MS Dhoni",             "Chennai Super Kings", "Wicket-keeper"),
    ("Ruturaj Gaikwad",      "Chennai Super Kings", "Batsman"),
    ("Ravindra Jadeja",      "Chennai Super Kings", "All-rounder"),
    ("Devon Conway",         "Chennai Super Kings", "Batsman"),
    ("Deepak Chahar",        "Chennai Super Kings", "Bowler"),
    ("Moeen Ali",            "Chennai Super Kings", "All-rounder"),
    ("Ambati Rayudu",        "Chennai Super Kings", "Batsman"),
    ("Shivam Dube",          "Chennai Super Kings", "All-rounder"),
    ("Tushar Deshpande",     "Chennai Super Kings", "Bowler"),
    ("Matheesha Pathirana",  "Chennai Super Kings", "Bowler"),
    ("Mitchell Santner",     "Chennai Super Kings", "All-rounder"),
    ("Rachin Ravindra",      "Chennai Super Kings", "Batsman"),
    ("Shardul Thakur",       "Chennai Super Kings", "All-rounder"),
    ("Simarjeet Singh",      "Chennai Super Kings", "Bowler"),
    ("Prashant Solanki",     "Chennai Super Kings", "Bowler"),

    # ── Royal Challengers Bengaluru (15) ─────────────────────────────
    ("Virat Kohli",          "Royal Challengers Bengaluru", "Batsman"),
    ("Faf du Plessis",       "Royal Challengers Bengaluru", "Batsman"),
    ("Glenn Maxwell",        "Royal Challengers Bengaluru", "All-rounder"),
    ("Mohammed Siraj",       "Royal Challengers Bengaluru", "Bowler"),
    ("Dinesh Karthik",       "Royal Challengers Bengaluru", "Wicket-keeper"),
    ("Rajat Patidar",        "Royal Challengers Bengaluru", "Batsman"),
    ("Cameron Green",        "Royal Challengers Bengaluru", "All-rounder"),
    ("Reece Topley",         "Royal Challengers Bengaluru", "Bowler"),
    ("Wanindu Hasaranga",    "Royal Challengers Bengaluru", "All-rounder"),
    ("Mahipal Lomror",       "Royal Challengers Bengaluru", "All-rounder"),
    ("Yash Dayal",           "Royal Challengers Bengaluru", "Bowler"),
    ("Anuj Rawat",           "Royal Challengers Bengaluru", "Wicket-keeper"),
    ("Suyash Prabhudessai",  "Royal Challengers Bengaluru", "Batsman"),
    ("Karn Sharma",          "Royal Challengers Bengaluru", "Bowler"),
    ("Akash Deep",           "Royal Challengers Bengaluru", "Bowler"),

    # ── Kolkata Knight Riders (15) ───────────────────────────────────
    ("Shreyas Iyer",         "Kolkata Knight Riders", "Batsman"),
    ("Andre Russell",        "Kolkata Knight Riders", "All-rounder"),
    ("Sunil Narine",         "Kolkata Knight Riders", "All-rounder"),
    ("Varun Chakravarthy",   "Kolkata Knight Riders", "Bowler"),
    ("Nitish Rana",          "Kolkata Knight Riders", "Batsman"),
    ("Rinku Singh",          "Kolkata Knight Riders", "Batsman"),
    ("Phil Salt",            "Kolkata Knight Riders", "Wicket-keeper"),
    ("Mitchel Starc",        "Kolkata Knight Riders", "Bowler"),
    ("Jason Roy",            "Kolkata Knight Riders", "Batsman"),
    ("Angkrish Raghuvanshi", "Kolkata Knight Riders", "Batsman"),
    ("Suyash Sharma",        "Kolkata Knight Riders", "Bowler"),
    ("Harshit Rana",         "Kolkata Knight Riders", "Bowler"),
    ("Ramandeep Singh",      "Kolkata Knight Riders", "All-rounder"),
    ("Manish Pandey",        "Kolkata Knight Riders", "Batsman"),
    ("Chetan Sakariya",      "Kolkata Knight Riders", "Bowler"),

    # ── Delhi Capitals (15) ──────────────────────────────────────────
    ("David Warner",         "Delhi Capitals", "Batsman"),
    ("Rishabh Pant",         "Delhi Capitals", "Wicket-keeper"),
    ("Axar Patel",           "Delhi Capitals", "All-rounder"),
    ("Kuldeep Yadav",        "Delhi Capitals", "Bowler"),
    ("Mitchell Marsh",       "Delhi Capitals", "All-rounder"),
    ("Jake Fraser-McGurk",   "Delhi Capitals", "Batsman"),
    ("Prithvi Shaw",         "Delhi Capitals", "Batsman"),
    ("Anrich Nortje",        "Delhi Capitals", "Bowler"),
    ("Tristan Stubbs",       "Delhi Capitals", "Batsman"),
    ("Mukesh Kumar",         "Delhi Capitals", "Bowler"),
    ("Praveen Dubey",        "Delhi Capitals", "Bowler"),
    ("Abishek Porel",        "Delhi Capitals", "Wicket-keeper"),
    ("Vicky Ostwal",         "Delhi Capitals", "Bowler"),
    ("Sumit Kumar",          "Delhi Capitals", "Bowler"),
    ("Ricky Bhui",           "Delhi Capitals", "Batsman"),

    # ── Punjab Kings (15) ────────────────────────────────────────────
    ("Shikhar Dhawan",       "Punjab Kings", "Batsman"),
    ("Sam Curran",           "Punjab Kings", "All-rounder"),
    ("Arshdeep Singh",       "Punjab Kings", "Bowler"),
    ("Liam Livingstone",     "Punjab Kings", "All-rounder"),
    ("Jonny Bairstow",       "Punjab Kings", "Wicket-keeper"),
    ("Kagiso Rabada",        "Punjab Kings", "Bowler"),
    ("Rahul Chahar",         "Punjab Kings", "Bowler"),
    ("Prabhsimran Singh",    "Punjab Kings", "Wicket-keeper"),
    ("Atharva Taide",        "Punjab Kings", "Batsman"),
    ("Harpreet Brar",        "Punjab Kings", "All-rounder"),
    ("Rilee Rossouw",        "Punjab Kings", "Batsman"),
    ("Vidwath Kaverappa",    "Punjab Kings", "Bowler"),
    ("Shivam Singh",         "Punjab Kings", "Batsman"),
    ("Baltej Singh",         "Punjab Kings", "Bowler"),
    ("Harshal Patel",        "Punjab Kings", "Bowler"),

    # ── Rajasthan Royals (15) ─────────────────────────────────────────
    ("Sanju Samson",         "Rajasthan Royals", "Wicket-keeper"),
    ("Jos Buttler",          "Rajasthan Royals", "Wicket-keeper"),
    ("Yuzvendra Chahal",     "Rajasthan Royals", "Bowler"),
    ("Trent Boult",          "Rajasthan Royals", "Bowler"),
    ("Shimron Hetmyer",      "Rajasthan Royals", "Batsman"),
    ("Devdutt Padikkal",     "Rajasthan Royals", "Batsman"),
    ("Jason Holder",         "Rajasthan Royals", "All-rounder"),
    ("Ravichandran Ashwin",  "Rajasthan Royals", "All-rounder"),
    ("Adam Zampa",           "Rajasthan Royals", "Bowler"),
    ("Yashasvi Jaiswal",     "Rajasthan Royals", "Batsman"),
    ("Dhruv Jurel",          "Rajasthan Royals", "Wicket-keeper"),
    ("Kuldeep Sen",          "Rajasthan Royals", "Bowler"),
    ("Navdeep Saini",        "Rajasthan Royals", "Bowler"),
    ("Rovman Powell",        "Rajasthan Royals", "Batsman"),
    ("Abid Mushtaq",         "Rajasthan Royals", "Bowler"),

    # ── Sunrisers Hyderabad (15) ──────────────────────────────────────
    ("Pat Cummins",          "Sunrisers Hyderabad", "All-rounder"),
    ("Heinrich Klaasen",     "Sunrisers Hyderabad", "Wicket-keeper"),
    ("Travis Head",          "Sunrisers Hyderabad", "Batsman"),
    ("Abhishek Sharma",      "Sunrisers Hyderabad", "Batsman"),
    ("Bhuvneshwar Kumar",    "Sunrisers Hyderabad", "Bowler"),
    ("T Natarajan",          "Sunrisers Hyderabad", "Bowler"),
    ("Aiden Markram",        "Sunrisers Hyderabad", "Batsman"),
    ("Marco Jansen",         "Sunrisers Hyderabad", "All-rounder"),
    ("Mayank Agarwal",       "Sunrisers Hyderabad", "Batsman"),
    ("Washington Sundar",    "Sunrisers Hyderabad", "All-rounder"),
    ("Glenn Phillips",       "Sunrisers Hyderabad", "Batsman"),
    ("Shahbaz Ahmed",        "Sunrisers Hyderabad", "All-rounder"),
    ("Umran Malik",          "Sunrisers Hyderabad", "Bowler"),
    ("Fazalhaq Farooqi",     "Sunrisers Hyderabad", "Bowler"),
    ("Akeal Hosein",         "Sunrisers Hyderabad", "Bowler"),

    # ── Lucknow Super Giants (15) ─────────────────────────────────────
    ("KL Rahul",             "Lucknow Super Giants", "Wicket-keeper"),
    ("Quinton de Kock",      "Lucknow Super Giants", "Wicket-keeper"),
    ("Marcus Stoinis",       "Lucknow Super Giants", "All-rounder"),
    ("Ravi Bishnoi",         "Lucknow Super Giants", "Bowler"),
    ("Nicholas Pooran",      "Lucknow Super Giants", "Wicket-keeper"),
    ("Deepak Hooda",         "Lucknow Super Giants", "All-rounder"),
    ("Mohsin Khan",          "Lucknow Super Giants", "Bowler"),
    ("Krunal Pandya",        "Lucknow Super Giants", "All-rounder"),
    ("Kyle Mayers",          "Lucknow Super Giants", "All-rounder"),
    ("Amit Mishra",          "Lucknow Super Giants", "Bowler"),
    ("Mark Wood",            "Lucknow Super Giants", "Bowler"),
    ("Prerak Mankad",        "Lucknow Super Giants", "All-rounder"),
    ("Yash Thakur",          "Lucknow Super Giants", "Bowler"),
    ("Swapnil Singh",        "Lucknow Super Giants", "All-rounder"),
    ("Ayush Badoni",         "Lucknow Super Giants", "Batsman"),

    # ── Gujarat Titans (15) ───────────────────────────────────────────
    ("Shubman Gill",         "Gujarat Titans", "Batsman"),
    ("Rashid Khan",          "Gujarat Titans", "Bowler"),
    ("Mohammed Shami",       "Gujarat Titans", "Bowler"),
    ("David Miller",         "Gujarat Titans", "Batsman"),
    ("Hardik Pandya",        "Gujarat Titans", "All-rounder"),  # note: may move teams
    ("Wriddhiman Saha",      "Gujarat Titans", "Wicket-keeper"),
    ("Vijay Shankar",        "Gujarat Titans", "All-rounder"),
    ("Darshan Nalkande",     "Gujarat Titans", "Bowler"),
    ("Alzarri Joseph",       "Gujarat Titans", "Bowler"),
    ("Abhinav Manohar",      "Gujarat Titans", "Batsman"),
    ("Noor Ahmad",           "Gujarat Titans", "Bowler"),
    ("Kane Williamson",      "Gujarat Titans", "Batsman"),
    ("Joshua Little",        "Gujarat Titans", "Bowler"),
    ("Sai Sudharsan",        "Gujarat Titans", "Batsman"),
    ("Rahul Tewatia",        "Gujarat Titans", "All-rounder"),
]

# ── In-memory stats cache ─────────────────────────────────────────────────────
_stats_cache: Dict[str, dict] = {}
_cache_built_at: float = 0
_CACHE_TTL = 24 * 60 * 60  # 24 hours


def _fetch_stats_for(name: str) -> dict:
    """Search cricapi by player name → fetch players_info → return T20 stats."""
    try:
        search_resp = call_cricket_api("players", {"search": name, "offset": 0})
        results = search_resp.get("data") if isinstance(search_resp.get("data"), list) else []
        if not results:
            return {}

        player_id = results[0].get("id", "")
        if not player_id:
            return {}

        info_resp = call_cricket_api("players_info", {"id": player_id})
        data = info_resp.get("data", {}) if info_resp.get("status") != "error" else {}
        stats_list = data.get("stats", [])

        def find(fn, kw):
            return next(
                (s for s in stats_list
                 if s.get("fn", "").lower() == fn
                 and kw in s.get("matchtype", "").lower()),
                {}
            )

        bat  = find("batting", "t20")
        bowl = find("bowling", "t20")

        def si(v):
            try: return int(v or 0)
            except: return 0

        def sf(v):
            try: return round(float(v or 0), 2)
            except: return 0.0

        return {
            "battingStyle":   data.get("battingStyle", "Right Hand Bat"),
            "bowlingStyle":   data.get("bowlingStyle", ""),
            "matches":        si(bat.get("Matches") or bat.get("Mat")),
            "runs":           si(bat.get("Runs")),
            "battingAverage": sf(bat.get("Ave") or bat.get("Avg")),
            "strikeRate":     sf(bat.get("SR")),
            "hundreds":       si(bat.get("100s") or bat.get("100")),
            "fifties":        si(bat.get("50s") or bat.get("50")),
            "wickets":        si(bowl.get("Wickets") or bowl.get("Wkts")),
            "bowlingAverage": sf(bowl.get("Ave") or bowl.get("Avg")),
            "economy":        sf(bowl.get("Econ")),
        }
    except Exception as ex:
        logger.warning(f"Stats fetch failed for {name}: {ex}")
        return {}


def _build_cache():
    global _cache_built_at
    logger.info("⏳ Building player stats cache from cricapi (background)...")
    seen = set()
    for (name, _, _) in IPL_SQUAD:
        if name in seen:
            continue
        seen.add(name)
        if name not in _stats_cache:
            _stats_cache[name] = _fetch_stats_for(name)
            time.sleep(0.4)  # polite pacing
    _cache_built_at = time.time()
    logger.info(f"✅ Player cache ready — {len(_stats_cache)} players loaded.")


def _ensure_cache():
    if time.time() - _cache_built_at > _CACHE_TTL:
        threading.Thread(target=_build_cache, daemon=True).start()


# Warm cache immediately on server start
threading.Thread(target=_build_cache, daemon=True).start()


def _make_player(name: str, team: str, role: str) -> dict:
    stats = _stats_cache.get(name, {})
    return {
        "id":             name.lower().replace(" ", "-"),
        "name":           name,
        "teamId":         team,
        "role":           role,
        "battingStyle":   stats.get("battingStyle", "Right Hand Bat"),
        "bowlingStyle":   stats.get("bowlingStyle", ""),
        "matches":        stats.get("matches", 0),
        "runs":           stats.get("runs", 0),
        "battingAverage": stats.get("battingAverage", 0.0),
        "strikeRate":     stats.get("strikeRate", 0.0),
        "hundreds":       stats.get("hundreds", 0),
        "fifties":        stats.get("fifties", 0),
        "wickets":        stats.get("wickets", 0),
        "bowlingAverage": stats.get("bowlingAverage", 0.0),
        "economy":        stats.get("economy", 0.0),
        "recentScores":   [],
        "statsReady":     bool(stats),
    }


@app.get("/players")
async def get_players(search: str = "", team: str = ""):
    _ensure_cache()
    # Normalise the requested team name so old spellings still match
    team_canon = canonical_team(team) if team else ""
    seen = set()
    result = []
    for (name, t, role) in IPL_SQUAD:
        if name in seen:
            continue
        seen.add(name)
        if search and search.lower() not in name.lower():
            continue
        if team_canon and team_canon.lower() not in t.lower():
            continue
        result.append(_make_player(name, t, role))

    return {
        "players": result,
        "total": len(result),
        "stats_ready": _cache_built_at > 0,
        "cache_age_minutes": round((time.time() - _cache_built_at) / 60, 1),
    }


@app.get("/players/{player_id}")
async def get_player(player_id: str):
    match = next(
        ((n, t, r) for (n, t, r) in IPL_SQUAD
         if n.lower().replace(" ", "-") == player_id),
        None
    )
    if not match:
        raise HTTPException(status_code=404, detail="Player not found")
    return _make_player(*match) 
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
