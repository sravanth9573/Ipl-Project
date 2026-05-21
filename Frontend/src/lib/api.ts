import axios from "axios";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

const API = axios.create({
  baseURL: API_BASE_URL,
});

export const getLiveMatches = async (limit = 10) => {
  const res = await API.get(`/matches/live?limit=${encodeURIComponent(limit)}`);
  return res.data.matches;
};

export const getUpcomingMatches = async (limit = 20) => {
  const res = await API.get(`/matches/upcoming?limit=${encodeURIComponent(limit)}`);
  return res.data.matches;
};

export const getCompletedMatches = async (limit = 20) => {
  const res = await API.get(`/matches/completed?limit=${encodeURIComponent(limit)}`);
  return res.data.matches;
};

export const getMatch = async (matchId: string) => {
  const res = await API.get(`/live-scorecard/${matchId}`);
  return res.data;
};

export const getPrediction = async (match: any) => {
  const payload = {
    team_a: match.team1,
    team_b: match.team2,
    venue: match.venue,
    toss_winner: match.tossWinner ?? match.team1,
    toss_decision: match.tossDecision ?? "bat",
  };
  const res = await API.post("/predict", payload);
  return res.data;
};

export const getStadium = async (venue: string) => {
  const res = await API.get(`/weather/${venue}`);
  return res.data;
};

// Maps IPL venue names to city names for OpenWeatherMap
const VENUE_TO_CITY: Record<string, string> = {
  "Narendra Modi Stadium, Ahmedabad": "Ahmedabad",
  "Wankhede Stadium, Mumbai": "Mumbai",
  "M. A. Chidambaram Stadium, Chennai": "Chennai",
  "Eden Gardens, Kolkata": "Kolkata",
  "M. Chinnaswamy Stadium, Bengaluru": "Bengaluru",
  "Rajiv Gandhi International Stadium, Hyderabad": "Hyderabad",
  "Sawai Mansingh Stadium, Jaipur": "Jaipur",
  "Punjab Cricket Association Stadium, Mohali": "Mohali",
  "Arun Jaitley Stadium, Delhi": "Delhi",
  "BRSABV Ekana Cricket Stadium, Lucknow": "Lucknow",
  "Ekana Cricket Stadium, Lucknow": "Lucknow",
};

export type WeatherData = {
  temperature: number;
  condition: string;
  description: string;
  humidity: number;
  windSpeed: number;
};

export const getWeatherForVenue = async (venue: string): Promise<WeatherData | null> => {
  const city = VENUE_TO_CITY[venue] ?? venue.split(",").pop()?.trim() ?? venue;
  const apiKey = import.meta.env.VITE_WEATHER_API_KEY;
  if (!apiKey) return null;

  const res = await fetch(
    `https://api.openweathermap.org/data/2.5/weather?q=${encodeURIComponent(city)},IN&appid=${apiKey}&units=metric`
  );
  if (!res.ok) return null;

  const data = await res.json();
  return {
    temperature: Math.round(data.main.temp),
    condition: data.weather[0].main,
    description: data.weather[0].description,
    humidity: data.main.humidity,
    windSpeed: Math.round(data.wind.speed),
  };
};

export const listMatches = async () => {
  const res = await API.get("/matches?type=all&limit=100");
  return res.data.matches;
};

export const listPlayers = async () => {
  const res = await API.get("/players");
  return res.data.players;
};

export const getPlayer = async (playerId: string) => {
  const res = await API.get(`/players/${playerId}`);
  return res.data;
};

export const listTeams = async () => {
  const res = await API.get("/teams");
  return res.data.teams;
};

export const getTeam = async (teamId: string) => {
  const res = await API.get("/teams");
  return res.data.teams.find(
    (t: any) => t.id === teamId
  );
};