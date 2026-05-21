from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from datetime import datetime
from typing import Optional, List
import requests
import logging
import os
import csv
from pathlib import Path

# =========================================================
# LOAD ENV
# =========================================================

load_dotenv(Path(__file__).parent / ".env")

# =========================================================
# LOGGER
# =========================================================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# =========================================================
# FASTAPI APP
# =========================================================

app = FastAPI(
    title="CrickPredict IPL 2026 API",
    version="4.0.0"
)

# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================================================
# ENV VARIABLES
# =========================================================

SPORTSMONK_API_KEY = os.getenv("SPORTSMONK_API_KEY", "").strip()
WEATHER_API_KEY    = (os.getenv("WEATHER_API_KEY") or os.getenv("VITE_WEATHER_API_KEY") or "").strip()

SPORTSMONK_BASE = "https://api.sportmonks.com/v3/cricket"
WEATHER_BASE    = "https://api.openweathermap.org/data/2.5"

# =========================================================
# TEAM COLORS
# =========================================================

TEAM_COLORS = {
    "Chennai Super Kings":          "#facc15",
    "Mumbai Indians":               "#2563eb",
    "Royal Challengers Bengaluru":  "#dc2626",
    "Kolkata Knight Riders":        "#7c3aed",
    "Sunrisers Hyderabad":          "#ea580c",
    "Rajasthan Royals":             "#ec4899",
    "Punjab Kings":                 "#ef4444",
    "Delhi Capitals":               "#3b82f6",
    "Gujarat Titans":               "#1e3a8a",
    "Lucknow Super Giants":         "#06b6d4",
}

TEAM_SHORT = {
    "Chennai Super Kings":          "CSK",
    "Mumbai Indians":               "MI",
    "Royal Challengers Bengaluru":  "RCB",
    "Kolkata Knight Riders":        "KKR",
    "Sunrisers Hyderabad":          "SRH",
    "Rajasthan Royals":             "RR",
    "Punjab Kings":                 "PBKS",
    "Delhi Capitals":               "DC",
    "Gujarat Titans":               "GT",
    "Lucknow Super Giants":         "LSG",
}

SHORT_TEAM_NAMES = {short: name for name, short in TEAM_SHORT.items()}
MATCHES_CSV = Path(__file__).parent / "data" / "2026 dataset" / "matches.csv"
HISTORICAL_MATCHES_CSV = Path(__file__).parent / "data" / "2008-2025 ipl dataset" / "matches.csv"

# Latest public table/fixtures fallback used only when SportMonks does not return
# usable IPL 2026 data. This keeps the app current instead of showing stale local
# sample rows or invented standings.
CURRENT_POINTS_TABLE = [
    ("Royal Challengers Bengaluru", 13, 9, 4, 0, 0, 18, 1.065),
    ("Gujarat Titans", 13, 8, 5, 0, 0, 16, 0.400),
    ("Sunrisers Hyderabad", 13, 8, 5, 0, 0, 16, 0.350),
    ("Rajasthan Royals", 13, 7, 6, 0, 0, 14, 0.083),
    ("Punjab Kings", 13, 6, 6, 0, 1, 13, 0.227),
    ("Kolkata Knight Riders", 13, 6, 6, 0, 1, 13, 0.011),
    ("Chennai Super Kings", 13, 6, 7, 0, 0, 12, -0.016),
    ("Delhi Capitals", 13, 6, 7, 0, 0, 12, -0.871),
    ("Mumbai Indians", 13, 4, 9, 0, 0, 8, -0.510),
    ("Lucknow Super Giants", 13, 4, 9, 0, 0, 8, -0.702),
]

CURRENT_UPCOMING_FIXTURES = [
    ("66", "2026-05-21T19:30:00+05:30", "Gujarat Titans", "Chennai Super Kings", "Narendra Modi Stadium, Ahmedabad"),
    ("67", "2026-05-22T19:30:00+05:30", "Sunrisers Hyderabad", "Royal Challengers Bengaluru", "Rajiv Gandhi International Stadium, Hyderabad"),
    ("68", "2026-05-23T19:30:00+05:30", "Lucknow Super Giants", "Punjab Kings", "Ekana Cricket Stadium, Lucknow"),
    ("69", "2026-05-24T15:30:00+05:30", "Mumbai Indians", "Rajasthan Royals", "Wankhede Stadium, Mumbai"),
    ("70", "2026-05-24T19:30:00+05:30", "Kolkata Knight Riders", "Delhi Capitals", "Eden Gardens, Kolkata"),
]

CURRENT_COMPLETED_MATCHES = [
    ("40", "2026-04-28", "Punjab Kings", "Rajasthan Royals", "PCA Stadium, Mullanpur", "Rajasthan Royals won by 6 wickets", "Rajasthan Royals"),
    ("41", "2026-04-29", "Mumbai Indians", "Sunrisers Hyderabad", "Wankhede Stadium, Mumbai", "Sunrisers Hyderabad won by 6 wickets", "Sunrisers Hyderabad"),
    ("42", "2026-04-30", "Gujarat Titans", "Royal Challengers Bengaluru", "Narendra Modi Stadium, Ahmedabad", "Gujarat Titans won by 4 wickets", "Gujarat Titans"),
    ("43", "2026-05-01", "Rajasthan Royals", "Delhi Capitals", "Sawai Mansingh Stadium, Jaipur", "Delhi Capitals won by 7 wickets", "Delhi Capitals"),
    ("44", "2026-05-02", "Chennai Super Kings", "Mumbai Indians", "MA Chidambaram Stadium, Chennai", "Chennai Super Kings won by 8 wickets", "Chennai Super Kings"),
    ("45", "2026-05-03", "Sunrisers Hyderabad", "Kolkata Knight Riders", "Rajiv Gandhi International Stadium, Hyderabad", "Kolkata Knight Riders won by 7 wickets", "Kolkata Knight Riders"),
    ("46", "2026-05-03", "Gujarat Titans", "Punjab Kings", "Narendra Modi Stadium, Ahmedabad", "Gujarat Titans won by 4 wickets", "Gujarat Titans"),
    ("47", "2026-05-04", "Mumbai Indians", "Lucknow Super Giants", "Wankhede Stadium, Mumbai", "Mumbai Indians won by 6 wickets", "Mumbai Indians"),
    ("48", "2026-05-05", "Delhi Capitals", "Chennai Super Kings", "Arun Jaitley Stadium, Delhi", "Chennai Super Kings won by 8 wickets", "Chennai Super Kings"),
    ("49", "2026-05-06", "Sunrisers Hyderabad", "Punjab Kings", "Rajiv Gandhi International Stadium, Hyderabad", "Sunrisers Hyderabad won by 33 runs", "Sunrisers Hyderabad"),
    ("50", "2026-05-07", "Lucknow Super Giants", "Royal Challengers Bengaluru", "Ekana Cricket Stadium, Lucknow", "Lucknow Super Giants won by 9 runs (DLS method)", "Lucknow Super Giants"),
    ("51", "2026-05-08", "Delhi Capitals", "Kolkata Knight Riders", "Arun Jaitley Stadium, Delhi", "Kolkata Knight Riders won by 8 wickets", "Kolkata Knight Riders"),
    ("52", "2026-05-09", "Rajasthan Royals", "Gujarat Titans", "Sawai Mansingh Stadium, Jaipur", "Gujarat Titans won by 77 runs", "Gujarat Titans"),
    ("53", "2026-05-10", "Chennai Super Kings", "Lucknow Super Giants", "MA Chidambaram Stadium, Chennai", "Chennai Super Kings won by 5 wickets", "Chennai Super Kings"),
    ("54", "2026-05-10", "Royal Challengers Bengaluru", "Mumbai Indians", "Shaheed Veer Narayan Singh Stadium, Raipur", "Royal Challengers Bengaluru won by 2 wickets", "Royal Challengers Bengaluru"),
    ("55", "2026-05-11", "Punjab Kings", "Delhi Capitals", "HPCA Stadium, Dharamshala", "Delhi Capitals won by 3 wickets", "Delhi Capitals"),
    ("56", "2026-05-12", "Gujarat Titans", "Sunrisers Hyderabad", "Narendra Modi Stadium, Ahmedabad", "Gujarat Titans won by 82 runs", "Gujarat Titans"),
    ("57", "2026-05-13", "Royal Challengers Bengaluru", "Kolkata Knight Riders", "Shaheed Veer Narayan Singh Stadium, Raipur", "Royal Challengers Bengaluru won by 6 wickets", "Royal Challengers Bengaluru"),
    ("58", "2026-05-14", "Punjab Kings", "Mumbai Indians", "HPCA Stadium, Dharamshala", "Mumbai Indians won by 6 wickets", "Mumbai Indians"),
    ("59", "2026-05-15", "Lucknow Super Giants", "Chennai Super Kings", "Ekana Cricket Stadium, Lucknow", "Lucknow Super Giants won by 7 wickets", "Lucknow Super Giants"),
    ("60", "2026-05-16", "Kolkata Knight Riders", "Gujarat Titans", "Eden Gardens, Kolkata", "Kolkata Knight Riders won by 29 runs", "Kolkata Knight Riders"),
    ("61", "2026-05-17", "Punjab Kings", "Royal Challengers Bengaluru", "HPCA Stadium, Dharamshala", "Royal Challengers Bengaluru won by 23 runs", "Royal Challengers Bengaluru"),
    ("62", "2026-05-17", "Delhi Capitals", "Rajasthan Royals", "Arun Jaitley Stadium, Delhi", "Delhi Capitals won by 5 wickets", "Delhi Capitals"),
    ("63", "2026-05-18", "Chennai Super Kings", "Sunrisers Hyderabad", "MA Chidambaram Stadium, Chennai", "Sunrisers Hyderabad won by 5 wickets", "Sunrisers Hyderabad"),
    ("64", "2026-05-19", "Rajasthan Royals", "Lucknow Super Giants", "Sawai Mansingh Stadium, Jaipur", "Rajasthan Royals won by 7 wickets", "Rajasthan Royals"),
    ("65", "2026-05-20", "Kolkata Knight Riders", "Mumbai Indians", "Eden Gardens, Kolkata", "Kolkata Knight Riders won by 4 wickets", "Kolkata Knight Riders"),
]

# =========================================================
# VENUES — full data (id, name, city, capacity)
# =========================================================

VENUES = [
    {"id": "wankhede",      "name": "Wankhede Stadium",                    "city": "Mumbai",      "capacity": 33108, "lat": 19.0440, "lon": 72.8258},
    {"id": "chidambaram",   "name": "MA Chidambaram Stadium",              "city": "Chennai",     "capacity": 50000, "lat": 13.0635, "lon": 80.2789},
    {"id": "chinnaswamy",   "name": "M. Chinnaswamy Stadium",              "city": "Bengaluru",   "capacity": 40000, "lat": 12.9793, "lon": 77.5996},
    {"id": "eden-gardens",  "name": "Eden Gardens",                         "city": "Kolkata",     "capacity": 68000, "lat": 22.5645, "lon": 88.3433},
    {"id": "arun-jaitley",  "name": "Arun Jaitley Stadium",                "city": "Delhi",       "capacity": 41820, "lat": 28.6366, "lon": 77.2336},
    {"id": "rajiv-gandhi",  "name": "Rajiv Gandhi International Stadium",  "city": "Hyderabad",   "capacity": 55000, "lat": 17.4059, "lon": 78.5501},
    {"id": "sawai-mansingh","name": "Sawai Mansingh Stadium",              "city": "Jaipur",      "capacity": 30000, "lat": 26.8934, "lon": 75.8097},
    {"id": "pca-mullanpur", "name": "PCA Stadium, Mullanpur",              "city": "Mohali",      "capacity": 33000, "lat": 30.7046, "lon": 76.7179},
    {"id": "narendra-modi", "name": "Narendra Modi Stadium",               "city": "Ahmedabad",   "capacity": 132000,"lat": 23.0908, "lon": 72.5959},
    {"id": "ekana",         "name": "Ekana Cricket Stadium",               "city": "Lucknow",     "capacity": 50000, "lat": 26.8528, "lon": 80.9491},
]

VENUE_BY_NAME = {v["name"]: v for v in VENUES}

# =========================================================
# IPL 2026 SQUADS — captain is first player per team
# =========================================================

IPL_SQUAD = [
    # Mumbai Indians — Captain: Hardik Pandya
    ("Hardik Pandya",       "Mumbai Indians",               "All-rounder"),  # Captain
    ("Rohit Sharma",        "Mumbai Indians",               "Batsman"),
    ("Suryakumar Yadav",    "Mumbai Indians",               "Batsman"),
    ("Jasprit Bumrah",      "Mumbai Indians",               "Bowler"),
    ("Tilak Varma",         "Mumbai Indians",               "Batsman"),
    ("Ryan Rickelton",      "Mumbai Indians",               "Wicket-keeper"),
    ("Quinton de Kock",     "Mumbai Indians",               "Wicket-keeper"),
    ("Robin Minz",          "Mumbai Indians",               "Wicket-keeper"),
    ("Will Jacks",          "Mumbai Indians",               "All-rounder"),
    ("Naman Dhir",          "Mumbai Indians",               "All-rounder"),
    ("Mitchell Santner",    "Mumbai Indians",               "All-rounder"),
    ("Shardul Thakur",      "Mumbai Indians",               "All-rounder"),
    ("Corbin Bosch",        "Mumbai Indians",               "All-rounder"),
    ("Raj Angad Bawa",      "Mumbai Indians",               "All-rounder"),
    ("Trent Boult",         "Mumbai Indians",               "Bowler"),
    ("Deepak Chahar",       "Mumbai Indians",               "Bowler"),
    ("AM Ghazanfar",        "Mumbai Indians",               "Bowler"),
    ("Mayank Markande",     "Mumbai Indians",               "Bowler"),
    ("Sherfane Rutherford", "Mumbai Indians",               "Batsman"),
    ("Ashwani Kumar",       "Mumbai Indians",               "Bowler"),
    ("Raghu Sharma",        "Mumbai Indians",               "Bowler"),

    # Chennai Super Kings — Captain: Ruturaj Gaikwad
    ("Ruturaj Gaikwad",     "Chennai Super Kings",          "Batsman"),  # Captain
    ("MS Dhoni",            "Chennai Super Kings",          "Wicket-keeper"),
    ("Sanju Samson",        "Chennai Super Kings",          "Wicket-keeper"),
    ("Dewald Brevis",       "Chennai Super Kings",          "Batsman"),
    ("Ayush Mhatre",        "Chennai Super Kings",          "Batsman"),
    ("Kartik Sharma",       "Chennai Super Kings",          "Batsman"),
    ("Sarfaraz Khan",       "Chennai Super Kings",          "Batsman"),
    ("Urvil Patel",         "Chennai Super Kings",          "Wicket-keeper"),
    ("Shivam Dube",         "Chennai Super Kings",          "All-rounder"),
    ("Jamie Overton",       "Chennai Super Kings",          "All-rounder"),
    ("Ramakrishna Ghosh",   "Chennai Super Kings",          "All-rounder"),
    ("Prashant Veer",       "Chennai Super Kings",          "All-rounder"),
    ("Matthew Short",       "Chennai Super Kings",          "All-rounder"),
    ("Aman Khan",           "Chennai Super Kings",          "All-rounder"),
    ("Zak Foulkes",         "Chennai Super Kings",          "All-rounder"),
    ("Khaleel Ahmed",       "Chennai Super Kings",          "Bowler"),
    ("Noor Ahmad",          "Chennai Super Kings",          "Bowler"),
    ("Anshul Kamboj",       "Chennai Super Kings",          "Bowler"),
    ("Mukesh Choudhary",    "Chennai Super Kings",          "Bowler"),
    ("Shreyas Gopal",       "Chennai Super Kings",          "Bowler"),
    ("Gurjapneet Singh",    "Chennai Super Kings",          "Bowler"),
    ("Nathan Ellis",        "Chennai Super Kings",          "Bowler"),
    ("Akeal Hosein",        "Chennai Super Kings",          "Bowler"),
    ("Matt Henry",          "Chennai Super Kings",          "Bowler"),
    ("Rahul Chahar",        "Chennai Super Kings",          "Bowler"),
    ("Spencer Johnson",     "Chennai Super Kings",          "Bowler"),

    # Royal Challengers Bengaluru — Captain: Rajat Patidar
    ("Rajat Patidar",       "Royal Challengers Bengaluru",  "Batsman"),  # Captain
    ("Virat Kohli",         "Royal Challengers Bengaluru",  "Batsman"),
    ("Devdutt Padikkal",    "Royal Challengers Bengaluru",  "Batsman"),
    ("Phil Salt",           "Royal Challengers Bengaluru",  "Wicket-keeper"),
    ("Jitesh Sharma",       "Royal Challengers Bengaluru",  "Wicket-keeper"),
    ("Tim David",           "Royal Challengers Bengaluru",  "Batsman"),
    ("Jacob Bethell",       "Royal Challengers Bengaluru",  "All-rounder"),
    ("Krunal Pandya",       "Royal Challengers Bengaluru",  "All-rounder"),
    ("Romario Shepherd",    "Royal Challengers Bengaluru",  "All-rounder"),
    ("Swapnil Singh",       "Royal Challengers Bengaluru",  "All-rounder"),
    ("Josh Hazlewood",      "Royal Challengers Bengaluru",  "Bowler"),
    ("Bhuvneshwar Kumar",   "Royal Challengers Bengaluru",  "Bowler"),
    ("Yash Dayal",          "Royal Challengers Bengaluru",  "Bowler"),
    ("Suyash Sharma",       "Royal Challengers Bengaluru",  "Bowler"),
    ("Rasikh Salam",        "Royal Challengers Bengaluru",  "Bowler"),
    ("Nuwan Thushara",      "Royal Challengers Bengaluru",  "Bowler"),
    ("Abhinandan Singh",    "Royal Challengers Bengaluru",  "Bowler"),

    # Kolkata Knight Riders — Captain: Ajinkya Rahane
    ("Ajinkya Rahane",      "Kolkata Knight Riders",        "Batsman"),  # Captain
    ("Rinku Singh",         "Kolkata Knight Riders",        "Batsman"),
    ("Angkrish Raghuvanshi","Kolkata Knight Riders",        "Batsman"),
    ("Manish Pandey",       "Kolkata Knight Riders",        "Batsman"),
    ("Rovman Powell",       "Kolkata Knight Riders",        "Batsman"),
    ("Finn Allen",          "Kolkata Knight Riders",        "Wicket-keeper"),
    ("Tim Seifert",         "Kolkata Knight Riders",        "Wicket-keeper"),
    ("Rahul Tripathi",      "Kolkata Knight Riders",        "Batsman"),
    ("Cameron Green",       "Kolkata Knight Riders",        "All-rounder"),
    ("Sunil Narine",        "Kolkata Knight Riders",        "All-rounder"),
    ("Rachin Ravindra",     "Kolkata Knight Riders",        "All-rounder"),
    ("Ramandeep Singh",     "Kolkata Knight Riders",        "All-rounder"),
    ("Anukul Roy",          "Kolkata Knight Riders",        "All-rounder"),
    ("Matheesha Pathirana", "Kolkata Knight Riders",        "Bowler"),
    ("Blessing Muzarabani", "Kolkata Knight Riders",        "Bowler"),
    ("Varun Chakaravarthy", "Kolkata Knight Riders",        "Bowler"),
    ("Vaibhav Arora",       "Kolkata Knight Riders",        "Bowler"),
    ("Navdeep Saini",       "Kolkata Knight Riders",        "Bowler"),
    ("Umran Malik",         "Kolkata Knight Riders",        "Bowler"),
    ("Harshit Rana",        "Kolkata Knight Riders",        "Bowler"),
    ("Saurabh Dubey",       "Kolkata Knight Riders",        "Bowler"),

    # Delhi Capitals — Captain: Axar Patel
    ("Axar Patel",          "Delhi Capitals",               "All-rounder"),  # Captain
    ("KL Rahul",            "Delhi Capitals",               "Wicket-keeper"),
    ("Karun Nair",          "Delhi Capitals",               "Batsman"),
    ("David Miller",        "Delhi Capitals",               "Batsman"),
    ("Pathum Nissanka",     "Delhi Capitals",               "Batsman"),
    ("Prithvi Shaw",        "Delhi Capitals",               "Batsman"),
    ("Abishek Porel",       "Delhi Capitals",               "Wicket-keeper"),
    ("Tristan Stubbs",      "Delhi Capitals",               "Batsman"),
    ("Nitish Rana",         "Delhi Capitals",               "All-rounder"),
    ("Sameer Rizvi",        "Delhi Capitals",               "All-rounder"),
    ("Ashutosh Sharma",     "Delhi Capitals",               "All-rounder"),
    ("Vipraj Nigam",        "Delhi Capitals",               "All-rounder"),
    ("Ajay Mandal",         "Delhi Capitals",               "All-rounder"),
    ("Mitchell Starc",      "Delhi Capitals",               "Bowler"),
    ("T. Natarajan",        "Delhi Capitals",               "Bowler"),
    ("Mukesh Kumar",        "Delhi Capitals",               "Bowler"),
    ("Kuldeep Yadav",       "Delhi Capitals",               "Bowler"),
    ("Kyle Jamieson",       "Delhi Capitals",               "Bowler"),
    ("Dushmantha Chameera", "Delhi Capitals",               "Bowler"),
    ("Lungisani Ngidi",     "Delhi Capitals",               "Bowler"),
    ("Auqib Nabi",          "Delhi Capitals",               "Bowler"),

    # Punjab Kings — Captain: Shreyas Iyer
    ("Shreyas Iyer",        "Punjab Kings",                 "Batsman"),  # Captain
    ("Prabhsimran Singh",   "Punjab Kings",                 "Wicket-keeper"),
    ("Vishnu Vinod",        "Punjab Kings",                 "Wicket-keeper"),
    ("Priyansh Arya",       "Punjab Kings",                 "Batsman"),
    ("Harnoor Pannu",       "Punjab Kings",                 "Batsman"),
    ("Nehal Wadhera",       "Punjab Kings",                 "Batsman"),
    ("Shashank Singh",      "Punjab Kings",                 "Batsman"),
    ("Musheer Khan",        "Punjab Kings",                 "All-rounder"),
    ("Marcus Stoinis",      "Punjab Kings",                 "All-rounder"),
    ("Cooper Connolly",     "Punjab Kings",                 "All-rounder"),
    ("Mitchell Owen",       "Punjab Kings",                 "All-rounder"),
    ("Marco Jansen",        "Punjab Kings",                 "All-rounder"),
    ("Azmatullah Omarzai",  "Punjab Kings",                 "All-rounder"),
    ("Harpreet Brar",       "Punjab Kings",                 "All-rounder"),
    ("Arshdeep Singh",      "Punjab Kings",                 "Bowler"),
    ("Yuzvendra Chahal",    "Punjab Kings",                 "Bowler"),
    ("Lockie Ferguson",     "Punjab Kings",                 "Bowler"),
    ("Vijaykumar Vyshak",   "Punjab Kings",                 "Bowler"),
    ("Xavier Bartlett",     "Punjab Kings",                 "Bowler"),
    ("Ben Dwarshuis",       "Punjab Kings",                 "Bowler"),
    ("Yash Thakur",         "Punjab Kings",                 "Bowler"),

    # Rajasthan Royals — Captain: Riyan Parag
    ("Riyan Parag",         "Rajasthan Royals",             "Batsman"),  # Captain
    ("Yashasvi Jaiswal",    "Rajasthan Royals",             "Batsman"),
    ("Vaibhav Suryavanshi", "Rajasthan Royals",             "Batsman"),
    ("Dhruv Jurel",         "Rajasthan Royals",             "Wicket-keeper"),
    ("Shimron Hetmyer",     "Rajasthan Royals",             "Batsman"),
    ("Jos Buttler",         "Rajasthan Royals",             "Wicket-keeper"),
    ("Donovan Ferreira",    "Rajasthan Royals",             "Batsman"),
    ("Ravindra Jadeja",     "Rajasthan Royals",             "All-rounder"),
    ("Wanindu Hasaranga",   "Rajasthan Royals",             "All-rounder"),
    ("Sam Curran",          "Rajasthan Royals",             "All-rounder"),
    ("Shubham Dubey",       "Rajasthan Royals",             "All-rounder"),
    ("Jofra Archer",        "Rajasthan Royals",             "Bowler"),
    ("Tushar Deshpande",    "Rajasthan Royals",             "Bowler"),
    ("Nandre Burger",       "Rajasthan Royals",             "Bowler"),
    ("Sandeep Sharma",      "Rajasthan Royals",             "Bowler"),
    ("Kwena Maphaka",       "Rajasthan Royals",             "Bowler"),
    ("Ravi Bishnoi",        "Rajasthan Royals",             "Bowler"),
    ("Kumar Kartikeya",     "Rajasthan Royals",             "Bowler"),
    ("Maheesh Theekshana",  "Rajasthan Royals",             "Bowler"),
    ("Akash Madhwal",       "Rajasthan Royals",             "Bowler"),

    # Sunrisers Hyderabad — Captain: Pat Cummins
    ("Pat Cummins",         "Sunrisers Hyderabad",          "All-rounder"),  # Captain
    ("Heinrich Klaasen",    "Sunrisers Hyderabad",          "Wicket-keeper"),
    ("Travis Head",         "Sunrisers Hyderabad",          "Batsman"),
    ("Abhishek Sharma",     "Sunrisers Hyderabad",          "Batsman"),
    ("Ishan Kishan",        "Sunrisers Hyderabad",          "Wicket-keeper"),
    ("Aniket Verma",        "Sunrisers Hyderabad",          "Batsman"),
    ("Abhinav Manohar",     "Sunrisers Hyderabad",          "Batsman"),
    ("Nitish Kumar Reddy",  "Sunrisers Hyderabad",          "All-rounder"),
    ("Washington Sundar",   "Sunrisers Hyderabad",          "All-rounder"),
    ("Shahbaz Ahmed",       "Sunrisers Hyderabad",          "All-rounder"),
    ("Kamindu Mendis",      "Sunrisers Hyderabad",          "All-rounder"),
    ("Harshal Patel",       "Sunrisers Hyderabad",          "Bowler"),
    ("Jaydev Unadkat",      "Sunrisers Hyderabad",          "Bowler"),
    ("David Payne",         "Sunrisers Hyderabad",          "Bowler"),
    ("Adam Zampa",          "Sunrisers Hyderabad",          "Bowler"),
    ("Eshan Malinga",       "Sunrisers Hyderabad",          "Bowler"),
    ("Brydon Carse",        "Sunrisers Hyderabad",          "Bowler"),
    ("Zeeshan Ansari",      "Sunrisers Hyderabad",          "Bowler"),
    ("Harsh Dubey",         "Sunrisers Hyderabad",          "Bowler"),

    # Lucknow Super Giants — Captain: Rishabh Pant
    ("Rishabh Pant",        "Lucknow Super Giants",         "Wicket-keeper"),  # Captain
    ("Nicholas Pooran",     "Lucknow Super Giants",         "Wicket-keeper"),
    ("Josh Inglis",         "Lucknow Super Giants",         "Wicket-keeper"),
    ("Aiden Markram",       "Lucknow Super Giants",         "Batsman"),
    ("Matthew Breetzke",    "Lucknow Super Giants",         "Batsman"),
    ("Himmat Singh",        "Lucknow Super Giants",         "Batsman"),
    ("Akshat Raghuwanshi",  "Lucknow Super Giants",         "Batsman"),
    ("Ayush Badoni",        "Lucknow Super Giants",         "Batsman"),
    ("Mitchell Marsh",      "Lucknow Super Giants",         "All-rounder"),
    ("Abdul Samad",         "Lucknow Super Giants",         "All-rounder"),
    ("Shahbaz Ahmed",       "Lucknow Super Giants",         "All-rounder"),
    ("Digvesh Rathi",       "Lucknow Super Giants",         "All-rounder"),
    ("Arjun Tendulkar",     "Lucknow Super Giants",         "All-rounder"),
    ("Mayank Yadav",        "Lucknow Super Giants",         "Bowler"),
    ("Mohammed Shami",      "Lucknow Super Giants",         "Bowler"),
    ("Avesh Khan",          "Lucknow Super Giants",         "Bowler"),
    ("Anrich Nortje",       "Lucknow Super Giants",         "Bowler"),
    ("Mohsin Khan",         "Lucknow Super Giants",         "Bowler"),
    ("Manimaran Siddharth", "Lucknow Super Giants",         "Bowler"),
    ("Prince Yadav",        "Lucknow Super Giants",         "Bowler"),

    # Gujarat Titans — Captain: Shubman Gill
    ("Shubman Gill",        "Gujarat Titans",               "Batsman"),  # Captain
    ("Jos Buttler",         "Gujarat Titans",               "Wicket-keeper"),
    ("Sai Sudharsan",       "Gujarat Titans",               "Batsman"),
    ("Kumar Kushagra",      "Gujarat Titans",               "Wicket-keeper"),
    ("Tom Banton",          "Gujarat Titans",               "Wicket-keeper"),
    ("Glenn Phillips",      "Gujarat Titans",               "Batsman"),
    ("Shahrukh Khan",       "Gujarat Titans",               "Batsman"),
    ("Rashid Khan",         "Gujarat Titans",               "All-rounder"),
    ("Washington Sundar",   "Gujarat Titans",               "All-rounder"),
    ("Rahul Tewatia",       "Gujarat Titans",               "All-rounder"),
    ("Sai Kishore",         "Gujarat Titans",               "All-rounder"),
    ("Jayant Yadav",        "Gujarat Titans",               "All-rounder"),
    ("Jason Holder",        "Gujarat Titans",               "All-rounder"),
    ("Nishant Sindhu",      "Gujarat Titans",               "All-rounder"),
    ("Mohd. Arshad Khan",   "Gujarat Titans",               "All-rounder"),
    ("Kagiso Rabada",       "Gujarat Titans",               "Bowler"),
    ("Mohammed Siraj",      "Gujarat Titans",               "Bowler"),
    ("Prasidh Krishna",     "Gujarat Titans",               "Bowler"),
    ("Manav Suthar",        "Gujarat Titans",               "Bowler"),
    ("Gurnoor Singh Brar",  "Gujarat Titans",               "Bowler"),
    ("Ishant Sharma",       "Gujarat Titans",               "Bowler"),
    ("Luke Wood",           "Gujarat Titans",               "Bowler"),
]

# Build captain map
TEAM_CAPTAINS = {}
for (pname, tname, _) in IPL_SQUAD:
    if tname not in TEAM_CAPTAINS:
        TEAM_CAPTAINS[tname] = pname

# =========================================================
# PYDANTIC
# =========================================================

class PredictRequest(BaseModel):
    team_a: str
    team_b: str
    venue: str
    toss_winner: Optional[str] = None
    toss_decision: Optional[str] = "bat"

# =========================================================
# SPORTSMONKS API HELPER
# =========================================================

def sportsmonk_get(endpoint: str, params: dict = None):
    if not SPORTSMONK_API_KEY:
        return {"error": "SPORTSMONK_API_KEY missing"}
    if params is None:
        params = {}
    params["api_token"] = SPORTSMONK_API_KEY
    url = f"{SPORTSMONK_BASE}/{endpoint}"
    try:
        response = requests.get(url, params=params, timeout=20)
        logger.info(f"SportsMonks → {url} → {response.status_code}")
        if response.status_code != 200:
            logger.error(response.text[:300])
            return {"error": response.text, "status": response.status_code}
        return response.json()
    except Exception as e:
        logger.error(str(e))
        return {"error": str(e)}

def _parse_csv_match_date(value: str) -> datetime:
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value.strip(), fmt)
        except ValueError:
            continue
    return datetime.min

def _to_int(value, default: int = 0) -> int:
    try:
        if value in ("", None):
            return default
        return int(float(value))
    except (TypeError, ValueError):
        return default

def _winner_from_scores(row: dict):
    team1 = SHORT_TEAM_NAMES.get(row.get("team1", ""), row.get("team1", "TBD"))
    team2 = SHORT_TEAM_NAMES.get(row.get("team2", ""), row.get("team2", "TBD"))
    result = str(row.get("match_result", "")).lower()

    if result == "abandoned":
        return None, "Match abandoned"

    first_score = _to_int(row.get("first_ings_score"))
    second_score = _to_int(row.get("second_ings_score"))
    second_wkts = _to_int(row.get("second_ings_wkts"))

    if first_score > second_score:
        margin = first_score - second_score
        return team1, f"{team1} won by {margin} runs"
    if second_score > first_score:
        wkts = max(10 - second_wkts, 0)
        return team2, f"{team2} won by {wkts} wickets"

    super_over_winner = SHORT_TEAM_NAMES.get(row.get("match_winner", ""), row.get("match_winner", ""))
    if super_over_winner:
        return super_over_winner, f"{super_over_winner} won after Super Over"
    return None, "Match tied"

def normalize_csv_match(row: dict):
    team1 = SHORT_TEAM_NAMES.get(row.get("team1", ""), row.get("team1", "TBD"))
    team2 = SHORT_TEAM_NAMES.get(row.get("team2", ""), row.get("team2", "TBD"))
    venue = row.get("venue", "Unknown Venue")
    result = str(row.get("match_result", "")).lower()
    match_date = _parse_csv_match_date(row.get("date", ""))

    if result == "abandoned":
        status = "completed"
    elif result == "completed":
        status = "completed"
    elif match_date and match_date.date() > datetime.now().date():
        status = "upcoming"
    else:
        status = "live"

    winner, result_text = _winner_from_scores(row)
    team1_score = "Yet to bat"
    team2_score = "Yet to bat"

    if row.get("first_ings_score"):
        team1_score = f"{row.get('first_ings_score', 0)}/{row.get('first_ings_wkts', 0)}"
    if row.get("second_ings_score"):
        team2_score = f"{row.get('second_ings_score', 0)}/{row.get('second_ings_wkts', 0)}"

    return {
        "id": str(row.get("match_id", "")),
        "team1": team1,
        "team2": team2,
        "date": match_date.isoformat() if match_date != datetime.min else row.get("date", ""),
        "team1Score": team1_score,
        "team2Score": team2_score,
        "venue": venue,
        "status": status,
        "statusText": result_text,
        "winner": winner,
        "result": result_text,
        "weather": get_weather(venue),
        "team1Color": TEAM_COLORS.get(team1, "#111827"),
        "team2Color": TEAM_COLORS.get(team2, "#374151"),
    }

def local_matches(type: str = "all", limit: int = 50):
    if not MATCHES_CSV.exists():
        return []

    with MATCHES_CSV.open(newline="", encoding="utf-8") as handle:
        matches = [normalize_csv_match(row) for row in csv.DictReader(handle)]

    existing_ids = {match["id"] for match in matches}
    matches.extend(
        match for match in current_completed_matches(100)
        if match["id"].replace("ipl-2026-", "") not in existing_ids
    )

    if type != "all":
        matches = [match for match in matches if match["status"] == type]
    elif not any(match["status"] == "upcoming" for match in matches):
        matches = matches + current_upcoming_matches(limit)

    if type == "completed":
        matches = sorted(matches, key=lambda match: match.get("date", ""), reverse=True)
    elif type == "upcoming" and not matches:
        matches = current_upcoming_matches(limit)

    return matches[:limit]

def current_upcoming_matches(limit: int = 20):
    matches = []
    for match_id, date, team1, team2, venue in CURRENT_UPCOMING_FIXTURES:
        matches.append({
            "id": f"ipl-2026-{match_id}",
            "team1": team1,
            "team2": team2,
            "date": date,
            "team1Score": "Yet to bat",
            "team2Score": "Yet to bat",
            "venue": venue,
            "status": "upcoming",
            "statusText": "Scheduled",
            "winner": None,
            "result": None,
            "weather": get_weather(venue),
            "team1Color": TEAM_COLORS.get(team1, "#111827"),
            "team2Color": TEAM_COLORS.get(team2, "#374151"),
        })
    return matches[:limit]

def current_completed_matches(limit: int = 50):
    matches = []
    for match_id, date, team1, team2, venue, result_text, winner in CURRENT_COMPLETED_MATCHES:
        matches.append({
            "id": f"ipl-2026-{match_id}",
            "team1": team1,
            "team2": team2,
            "date": date,
            "team1Score": result_text,
            "team2Score": "",
            "venue": venue,
            "status": "completed",
            "statusText": result_text,
            "winner": winner,
            "result": result_text,
            "weather": get_weather(venue),
            "team1Color": TEAM_COLORS.get(team1, "#111827"),
            "team2Color": TEAM_COLORS.get(team2, "#374151"),
        })
    return matches[:limit]

def canonical_team_name(value: str) -> str:
    name = SHORT_TEAM_NAMES.get(str(value).strip(), str(value).strip())
    aliases = {
        "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
        "Kings XI Punjab": "Punjab Kings",
        "Delhi Daredevils": "Delhi Capitals",
        "Deccan Chargers": "Sunrisers Hyderabad",
    }
    return aliases.get(name, name)

def _rate(wins: int, played: int, default: float = 0.5) -> float:
    return wins / played if played else default

def prediction_match_history():
    rows = []

    if HISTORICAL_MATCHES_CSV.exists():
        with HISTORICAL_MATCHES_CSV.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if str(row.get("result", "")).lower() != "normal":
                    continue
                winner = canonical_team_name(row.get("winner", ""))
                team1 = canonical_team_name(row.get("team1", ""))
                team2 = canonical_team_name(row.get("team2", ""))
                if not winner or winner not in (team1, team2):
                    continue
                rows.append({
                    "date": row.get("date", ""),
                    "team1": team1,
                    "team2": team2,
                    "winner": winner,
                    "venue": row.get("venue", ""),
                })

    if MATCHES_CSV.exists():
        with MATCHES_CSV.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if str(row.get("match_result", "")).lower() != "completed":
                    continue
                winner, _ = _winner_from_scores(row)
                if not winner:
                    continue
                rows.append({
                    "date": row.get("date", ""),
                    "team1": canonical_team_name(row.get("team1", "")),
                    "team2": canonical_team_name(row.get("team2", "")),
                    "winner": canonical_team_name(winner),
                    "venue": row.get("venue", ""),
                })

    return rows

def _team_history_stats(team1: str, team2: str, venue: str):
    team1 = canonical_team_name(team1)
    team2 = canonical_team_name(team2)
    history = prediction_match_history()

    def played_by(team):
        return [m for m in history if team in (m["team1"], m["team2"])]

    def won_by(team, rows):
        return sum(1 for m in rows if m["winner"] == team)

    t1_all = played_by(team1)
    t2_all = played_by(team2)
    h2h = [m for m in history if {m["team1"], m["team2"]} == {team1, team2}]
    venue_key = venue.lower().split(",")[0]
    at_venue = [m for m in history if venue_key and venue_key in str(m["venue"]).lower()]
    t1_venue = [m for m in at_venue if team1 in (m["team1"], m["team2"])]
    t2_venue = [m for m in at_venue if team2 in (m["team1"], m["team2"])]

    recent_1 = t1_all[-8:]
    recent_2 = t2_all[-8:]
    points_rate = {
        canonical_team_name(team): _rate(wins, played - abandoned)
        for team, played, wins, _losses, _ties, abandoned, _points, _nrr in CURRENT_POINTS_TABLE
    }

    return {
        "team1": team1,
        "team2": team2,
        "overall1": _rate(won_by(team1, t1_all), len(t1_all)),
        "overall2": _rate(won_by(team2, t2_all), len(t2_all)),
        "h2h1": _rate(won_by(team1, h2h), len(h2h)),
        "h2h2": _rate(won_by(team2, h2h), len(h2h)),
        "recent1": _rate(won_by(team1, recent_1), len(recent_1)),
        "recent2": _rate(won_by(team2, recent_2), len(recent_2)),
        "venue1": _rate(won_by(team1, t1_venue), len(t1_venue)),
        "venue2": _rate(won_by(team2, t2_venue), len(t2_venue)),
        "points1": points_rate.get(team1, 0.5),
        "points2": points_rate.get(team2, 0.5),
        "sample": {
            "overall": [len(t1_all), len(t2_all)],
            "headToHead": len(h2h),
            "venue": [len(t1_venue), len(t2_venue)],
            "recentMatches": [len(recent_1), len(recent_2)],
        },
    }

# =========================================================
# WEATHER
# =========================================================

def get_weather(venue: str):
    fallback = {
        "temperature": 30,
        "condition": "Moderate",
        "description": "weather unavailable",
        "humidity": 60,
        "wind_speed": 10,
        "source": "fallback",
    }
    try:
        # Try exact match first, then strip ", City" suffix, then partial match
        v = VENUE_BY_NAME.get(venue)
        if not v:
            # Strip city suffix e.g. "Narendra Modi Stadium, Ahmedabad" -> "Narendra Modi Stadium"
            base = venue.split(",")[0].strip()
            v = VENUE_BY_NAME.get(base)
        if not v:
            # Partial match — find first venue whose name appears in the string
            for name, data in VENUE_BY_NAME.items():
                if name.lower() in venue.lower() or venue.lower() in name.lower():
                    v = data
                    break
        if not v or not WEATHER_API_KEY:
            return fallback

        response = requests.get(
            f"{WEATHER_BASE}/weather",
            params={"lat": v["lat"], "lon": v["lon"], "appid": WEATHER_API_KEY, "units": "metric"},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        temp = data["main"]["temp"]
        condition = "Hot 🔥" if temp >= 35 else ("Cold ❄️" if temp <= 20 else "Moderate 🌤")
        return {
            "temperature": round(temp),
            "condition": condition,
            "description": data["weather"][0]["description"],
            "humidity": data["main"].get("humidity", 60),
            "wind_speed": data.get("wind", {}).get("speed", 0),
            "pressure": data["main"].get("pressure", 1013),
            "source": "openweathermap",
        }
    except Exception as exc:
        logger.warning("Weather lookup failed for %s: %s", venue, exc)
        return fallback

# =========================================================
# NORMALIZE MATCH from Sportmonks
# =========================================================

def normalize_match(fix: dict):
    try:
        participants = fix.get("participants", [])
        localteam    = participants[0] if len(participants) > 0 else {}
        visitorteam  = participants[1] if len(participants) > 1 else {}

        runs = fix.get("runs", [])
        local_score   = "Yet to bat"
        visitor_score = "Yet to bat"
        if len(runs) >= 1:
            r = runs[0]
            local_score = f"{r.get('score',0)}/{r.get('wickets',0)} ({r.get('overs',0)})"
        if len(runs) >= 2:
            r = runs[1]
            visitor_score = f"{r.get('score',0)}/{r.get('wickets',0)} ({r.get('overs',0)})"

        venue_name = "Unknown Venue"
        if isinstance(fix.get("venue"), dict):
            venue_name = fix["venue"].get("name", "Unknown Venue")

        weather = get_weather(venue_name)

        status_raw = str(fix.get("status", "")).lower()
        if "live" in status_raw:
            status = "live"
        elif "finished" in status_raw:
            status = "completed"
        else:
            status = "upcoming"

        team1 = localteam.get("name", "TBD")
        team2 = visitorteam.get("name", "TBD")
        date  = str(fix.get("starting_at") or fix.get("date") or "")

        return {
            "id":         str(fix.get("id", "")),
            "team1":      team1,
            "team2":      team2,
            "date":       date,
            "team1Score": local_score,
            "team2Score": visitor_score,
            "venue":      venue_name,
            "status":     status,
            "statusText": fix.get("note") or status_raw,
            "winner":     fix.get("winner_team", {}).get("name") if isinstance(fix.get("winner_team"), dict) else None,
            "weather":    weather,
            "team1Color": TEAM_COLORS.get(team1, "#111827"),
            "team2Color": TEAM_COLORS.get(team2, "#374151"),
        }
    except Exception as e:
        logger.error(f"normalize_match error: {e}")
        return None

# =========================================================
# ROOT
# =========================================================

@app.get("/")
async def root():
    return {"status": "success", "message": "CrickPredict API Running 🚀", "timestamp": datetime.now().isoformat()}

# =========================================================
# STATUS
# =========================================================

@app.get("/status")
async def status():
    sportsmonks_status = "missing"
    sportsmonks_message = "SPORTSMONK_API_KEY is missing"

    if SPORTSMONK_API_KEY:
        probe = sportsmonk_get("livescores", {"per_page": 1})
        if isinstance(probe, dict) and probe.get("data") is not None:
            sportsmonks_status = "connected"
            sportsmonks_message = "Live cricket provider is available"
        elif isinstance(probe, dict) and probe.get("status") == 403:
            sportsmonks_status = "blocked"
            sportsmonks_message = "SportMonks key exists, but this plan cannot access cricket livescores/fixtures"
        else:
            sportsmonks_status = "disconnected"
            sportsmonks_message = str((probe or {}).get("error", "Unable to reach SportMonks"))

    return {
        "sportsmonks": sportsmonks_status,
        "sportsmonks_message": sportsmonks_message,
        "weather":     "connected" if WEATHER_API_KEY     else "missing",
        "predictions": "connected",
        "auto_update": {
            "live_scores": sportsmonks_status == "connected",
            "points_table": sportsmonks_status == "connected",
            "fallback_data": sportsmonks_status != "connected",
        },
        "timestamp":   datetime.now().isoformat(),
    }

# =========================================================
# ALL MATCHES  — supports ?type=all|live|upcoming|completed
# =========================================================

@app.get("/matches")
async def all_matches(type: str = "all", limit: int = 50):
    includes = "participants,runs,venue"

    if type == "live":
        payload  = sportsmonk_get("livescores", {"include": includes})
    elif type == "upcoming":
        payload  = sportsmonk_get("fixtures", {"filter[status]": "NS", "include": includes})
    elif type == "completed":
        payload  = sportsmonk_get("fixtures", {"filter[status]": "Finished", "include": includes})
    else:
        payload  = sportsmonk_get("fixtures", {"include": includes})

    fixtures = payload.get("data", []) if isinstance(payload, dict) else []
    matches  = [m for fix in fixtures if (m := normalize_match(fix)) is not None]
    if not matches:
        matches = local_matches(type, limit)

    return {"status": "success", "matches": matches[:limit]}

# =========================================================
# LIVE MATCHES
# =========================================================

@app.get("/matches/live")
async def live_matches(limit: int = 10):
    payload  = sportsmonk_get("livescores", {"include": "participants,runs,venue"})
    fixtures = payload.get("data", []) if isinstance(payload, dict) else []
    matches  = [m for fix in fixtures if (m := normalize_match(fix)) is not None]
    if not matches:
        matches = local_matches("live", limit)
    return {"status": "success", "matches": matches[:limit]}

# =========================================================
# UPCOMING MATCHES
# =========================================================

@app.get("/matches/upcoming")
async def upcoming_matches(limit: int = 10):
    payload  = sportsmonk_get("fixtures", {"filter[status]": "NS", "include": "participants,venue"})
    fixtures = payload.get("data", []) if isinstance(payload, dict) else []
    matches  = [m for fix in fixtures if (m := normalize_match(fix)) is not None]
    if not matches:
        matches = local_matches("upcoming", limit)
    return {"status": "success", "matches": matches[:limit]}

# =========================================================
# COMPLETED MATCHES
# =========================================================

@app.get("/matches/completed")
async def completed_matches(limit: int = 10):
    payload  = sportsmonk_get("fixtures", {"filter[status]": "Finished", "include": "participants,runs,venue"})
    fixtures = payload.get("data", []) if isinstance(payload, dict) else []
    matches  = [m for fix in fixtures if (m := normalize_match(fix)) is not None]
    if not matches:
        matches = local_matches("completed", limit)
    return {"status": "success", "matches": matches[:limit]}

# =========================================================
# LIVE SCORECARD  (ball-by-ball included)
# =========================================================

@app.get("/live-scorecard/{match_id}")
async def live_scorecard(match_id: str):
    payload = sportsmonk_get(
        f"fixtures/{match_id}",
        {"include": "participants,runs,balls,venue,scoreboards"}
    )
    data = payload.get("data", {}) if isinstance(payload, dict) else {}
    if not data:
        raise HTTPException(status_code=404, detail="Match not found")

    # Parse balls for ball-by-ball commentary
    balls = data.get("balls") or []
    ball_by_ball = [
        {
            "over":    b.get("over",  0),
            "ball":    b.get("ball",  0),
            "runs":    b.get("runs",  0),
            "score":   b.get("score", ""),
            "event":   b.get("event", ""),
            "batter":  (b.get("batsman",  {}) or {}).get("fullname", ""),
            "bowler":  (b.get("bowler",   {}) or {}).get("fullname", ""),
        }
        for b in balls if isinstance(b, dict)
    ]

    return {
        "status":      "success",
        "match":       normalize_match({**data, "participants": data.get("participants", [])}),
        "ballByBall":  ball_by_ball[-30:],  # last 30 balls
        "source":      "sportmonks",
    }

# =========================================================
# BALL BY BALL
# =========================================================

@app.get("/live-match/{match_id}/ball-by-ball")
async def ball_by_ball(match_id: str):
    payload = sportsmonk_get(f"fixtures/{match_id}", {"include": "balls"})
    balls   = (payload.get("data") or {}).get("balls") or []
    parsed  = [
        {
            "over":  b.get("over",  0),
            "ball":  b.get("ball",  0),
            "runs":  b.get("runs",  0),
            "score": b.get("score", ""),
            "event": b.get("event", ""),
        }
        for b in balls if isinstance(b, dict)
    ]
    return {"status": "success", "balls": parsed}

# =========================================================
# POINTS TABLE  — normalized for frontend { standings: [...] }
# =========================================================

@app.get("/points-table")
async def points_table():
    # Try Sportmonks standings (season_id 19 = IPL 2026, adjust if needed)
    payload = sportsmonk_get("standings/seasons/19")
    data    = payload.get("data", []) if isinstance(payload, dict) else []

    standings = []
    for idx, row in enumerate(data):
        team_name = ""
        if isinstance(row.get("team"), dict):
            team_name = row["team"].get("name", "")
        elif isinstance(row.get("participant"), dict):
            team_name = row["participant"].get("name", "")

        standings.append({
            "teamId":   team_name or f"team-{idx+1}",
            "teamName": team_name or f"Team {idx+1}",
            "played":   row.get("games_played", row.get("played",  0)),
            "won":      row.get("won",           row.get("win",     0)),
            "lost":     row.get("lost",          row.get("lose",    0)),
            "nrr":      float(row.get("nrr",     row.get("points_per_game", 0)) or 0),
            "points":   row.get("points",        row.get("overall_standing_points", 0)),
            "color":    TEAM_COLORS.get(team_name, "#6b7280"),
        })

    # If Sportmonks returns no data, fall back to latest public IPL 2026 table.
    if not standings:
        for tn, p, w, l, ties, abandoned, pts, nrr in CURRENT_POINTS_TABLE:
            standings.append({
                "teamId":   tn, "teamName": tn,
                "played":   p,  "won": w, "lost": l,
                "ties": ties, "abandoned": abandoned,
                "points":   pts,"nrr": nrr,
                "color":    TEAM_COLORS.get(tn, "#6b7280"),
            })

    return {"status": "success", "standings": standings}

# =========================================================
# TEAMS — full info with captain, squad counts, colors
# =========================================================

def _recent_form(team_name: str, completed_matches: Optional[List[dict]] = None, limit: int = 5):
    if completed_matches is None:
        completed_matches = local_matches("completed", limit=100)

    normalized_team = canonical_team_name(team_name)
    form = []

    for match in completed_matches:
        if normalized_team not in (match.get("team1"), match.get("team2")):
            continue

        winner = match.get("winner")
        if winner == normalized_team:
            form.append("W")
        elif winner:
            form.append("L")
        else:
            form.append("N")

        if len(form) >= limit:
            break

    while len(form) < limit:
        form.append("N")

    return form


@app.get("/teams")
async def list_teams():
    completed_matches = local_matches("completed", limit=100)
    teams = []
    for idx, (name, color) in enumerate(TEAM_COLORS.items(), 1):
        squad = [
            {
                "id":            pname.lower().replace(" ", "-"),
                "name":          pname,
                "teamId":        team_name,
                "role":          role,
                "isCaptain":     pname == TEAM_CAPTAINS.get(name),
                "battingStyle":  "Right Hand Bat",
                "bowlingStyle":  "",
                "matches":       0,
                "runs":          0,
                "battingAverage":0.0,
                "strikeRate":    0.0,
                "hundreds":      0,
                "fifties":       0,
                "wickets":       0,
                "bowlingAverage":0.0,
                "economy":       0.0,
                "recentScores":  [],
                "statsReady":    False,
            }
            for (pname, team_name, role) in IPL_SQUAD
            if team_name == name
        ]
        captain  = TEAM_CAPTAINS.get(name, "")
        teams.append({
            "id":            TEAM_SHORT.get(name, str(idx)).lower(),
            "name":          name,
            "shortName":     TEAM_SHORT.get(name, ""),
            "color":         color,
            "city":          _team_city(name),
            "captain":       captain,
            "squadSize":     len(squad),
            "squad":         squad,
            "recentForm":    _recent_form(name, completed_matches, limit=5),
            "rankingTest":   0,
            "rankingOdi":    0,
            "rankingT20":    0,
            "batsmen":       sum(1 for p in squad if p["role"] == "Batsman"),
            "allRounders":   sum(1 for p in squad if p["role"] == "All-rounder"),
            "bowlers":       sum(1 for p in squad if p["role"] == "Bowler"),
            "wicketKeepers": sum(1 for p in squad if p["role"] == "Wicket-keeper"),
        })
    return {"status": "success", "teams": teams}

def _team_city(name: str) -> str:
    cities = {
        "Chennai Super Kings": "Chennai", "Mumbai Indians": "Mumbai",
        "Royal Challengers Bengaluru": "Bengaluru", "Kolkata Knight Riders": "Kolkata",
        "Delhi Capitals": "Delhi", "Sunrisers Hyderabad": "Hyderabad",
        "Punjab Kings": "Mohali", "Rajasthan Royals": "Jaipur",
        "Gujarat Titans": "Ahmedabad", "Lucknow Super Giants": "Lucknow",
    }
    return cities.get(name, name)

# =========================================================
# TEAM DETAILS
# =========================================================

@app.get("/teams/{team_id}")
async def get_team(team_id: str):
    teams_data = await list_teams()
    team = next(
        (t for t in teams_data["teams"]
         if t["id"] == team_id.lower() or t["shortName"].lower() == team_id.lower()),
        None
    )
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    full_name = team["name"]
    squad_grouped = {"Batsmen": [], "Wicket-keepers": [], "All-rounders": [], "Bowlers": []}
    for (pname, tname, role) in IPL_SQUAD:
        if tname != full_name:
            continue
        entry = {
            "id":        pname.lower().replace(" ", "-"),
            "name":      pname,
            "role":      role,
            "isCaptain": pname == team["captain"],
        }
        if role == "Wicket-keeper":    squad_grouped["Wicket-keepers"].append(entry)
        elif role == "Batsman":        squad_grouped["Batsmen"].append(entry)
        elif role == "All-rounder":    squad_grouped["All-rounders"].append(entry)
        elif role == "Bowler":         squad_grouped["Bowlers"].append(entry)

    return {**team, "squad": squad_grouped}

# =========================================================
# PLAYERS — from IPL_SQUAD (with optional team filter)
# =========================================================

@app.get("/players")
async def list_players(team: str = "", search: str = "", limit: int = 200):
    players = []
    for (pname, tname, role) in IPL_SQUAD:
        if team   and team.lower()   not in tname.lower():  continue
        if search and search.lower() not in pname.lower():  continue
        players.append({
            "id":            pname.lower().replace(" ", "-"),
            "name":          pname,
            "teamId":        tname,
            "role":          role,
            "isCaptain":     pname == TEAM_CAPTAINS.get(tname),
            "battingStyle":  "Right Hand Bat",
            "bowlingStyle":  "",
            "matches":       0,
            "runs":          0,
            "battingAverage":0.0,
            "strikeRate":    0.0,
            "hundreds":      0,
            "fifties":       0,
            "wickets":       0,
            "bowlingAverage":0.0,
            "economy":       0.0,
            "recentScores":  [],
            "statsReady":    False,
        })
    return {"status": "success", "players": players[:limit]}

# =========================================================
# PLAYER DETAILS — from Sportmonks
# =========================================================

@app.get("/players/{player_id}")
async def get_player(player_id: str):
    # Find in squad first
    squad_player = next(
        ((n, t, r) for (n, t, r) in IPL_SQUAD
         if n.lower().replace(" ", "-") == player_id.lower()),
        None
    )
    # Try fetching live stats from Sportmonks
    payload = sportsmonk_get(f"players/{player_id}", {"include": "career,country"})
    data    = payload.get("data", {}) if isinstance(payload, dict) else {}

    base = {
        "id":            player_id,
        "name":          squad_player[0] if squad_player else player_id,
        "teamId":        squad_player[1] if squad_player else "Unknown",
        "role":          squad_player[2] if squad_player else "Unknown",
        "battingStyle":  data.get("battingstyle", "Right Hand Bat"),
        "bowlingStyle":  data.get("bowlingstyle", ""),
        "image":         data.get("image_path", ""),
        "country":       (data.get("country") or {}).get("name", "India"),
    }
    # Career T20 stats
    for c in (data.get("career") or []):
        if c.get("type") == "T20":
            bat  = c.get("batting",  {}) or {}
            bowl = c.get("bowling",  {}) or {}
            base.update({
                "matches":        bat.get("matches",     0),
                "runs":           bat.get("runs",        0),
                "battingAverage": float(bat.get("average",      0) or 0),
                "strikeRate":     float(bat.get("strike_rate",  0) or 0),
                "hundreds":       bat.get("hundreds",    0),
                "fifties":        bat.get("fifties",     0),
                "wickets":        bowl.get("wickets",    0),
                "bowlingAverage": float(bowl.get("average",     0) or 0),
                "economy":        float(bowl.get("econ",        0) or 0),
            })
            break

    return base

# =========================================================
# VENUES — full objects (id, name, city, capacity)
# =========================================================

@app.get("/venues")
async def venues():
    return {
        "status": "success",
        "venues": [
            {
                "id":       v["id"],
                "name":     v["name"],
                "city":     v["city"],
                "capacity": v["capacity"],
            }
            for v in VENUES
        ],
    }

# =========================================================
# WEATHER ROUTE
# =========================================================

@app.get("/weather/{venue:path}")
async def weather_route(venue: str):
    return get_weather(venue)

@app.get("/weather")
async def weather_route_query(venue: str = Query(..., description="Venue name")):
    return get_weather(venue)

# =========================================================
# PREDICTION  — returns prob_a / prob_b (frontend expects these)
# =========================================================

@app.post("/predict")
async def predict(request: PredictRequest):
    stats = _team_history_stats(request.team_a, request.team_b, request.venue)
    team_a = stats["team1"]
    team_b = stats["team2"]

    score_a = (
        stats["overall1"] * 0.25 +
        stats["h2h1"] * 0.20 +
        stats["recent1"] * 0.25 +
        stats["venue1"] * 0.15 +
        stats["points1"] * 0.15
    )
    score_b = (
        stats["overall2"] * 0.25 +
        stats["h2h2"] * 0.20 +
        stats["recent2"] * 0.25 +
        stats["venue2"] * 0.15 +
        stats["points2"] * 0.15
    )

    toss_winner = canonical_team_name(request.toss_winner or "")
    if toss_winner == team_a:
        score_a += 0.03
    elif toss_winner == team_b:
        score_b += 0.03

    total = max(score_a + score_b, 0.01)
    raw_a = score_a / total
    raw_a = min(max(raw_a, 0.15), 0.85)
    prob_a = round(raw_a * 100)
    prob_b = 100 - prob_a
    winner = team_a if prob_a >= prob_b else team_b

    return {
        "status":             "success",
        "winner":             winner,
        # both naming conventions so frontend never breaks
        "prob_a":             prob_a,
        "prob_b":             prob_b,
        "team1_probability":  prob_a,
        "team2_probability":  prob_b,
        "confidence":         abs(prob_a - prob_b),
        "team1_color":        TEAM_COLORS.get(team_a),
        "team2_color":        TEAM_COLORS.get(team_b),
        "factors": [
            {"label": "2008-2025 + 2026 Overall Record", "weight": 0.25},
            {"label": "Head-to-Head Record", "weight": 0.20},
            {"label": "Recent Match Form", "weight": 0.25},
            {"label": "Venue Record", "weight": 0.15},
            {"label": "Current Points Table Form", "weight": 0.15},
        ],
        "sample": stats["sample"],
    }

# =========================================================
# RUN SERVER
# =========================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
