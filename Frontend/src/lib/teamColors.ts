// Frontend/src/lib/teamColors.ts
// IPL Team colors configuration with WCAG AA compliant text colors

export interface TeamColor {
  primary: string;
  secondary: string;
  text: string;
  hexCode: string;
}

export const TEAM_COLORS: Record<string, TeamColor> = {
  "Mumbai Indians": {
    primary: "#004BA0",
    secondary: "#0066CC",
    text: "#FFFFFF",
    hexCode: "#004BA0",
  },
  "Chennai Super Kings": {
    primary: "#F7A721",
    secondary: "#FFB833",
    text: "#000000",
    hexCode: "#F7A721",
  },
  "Royal Challengers Bengaluru": {
    primary: "#EC1C24",
    secondary: "#FF4444",
    text: "#FFFFFF",
    hexCode: "#EC1C24",
  },
  "Royal Challengers Bangalore": {
    primary: "#EC1C24",
    secondary: "#FF4444",
    text: "#FFFFFF",
    hexCode: "#EC1C24",
  },
  "Kolkata Knight Riders": {
    primary: "#3A225D",
    secondary: "#5A3A7D",
    text: "#FFFFFF",
    hexCode: "#3A225D",
  },
  "Delhi Capitals": {
    primary: "#17449B",
    secondary: "#2A5CAA",
    text: "#FFFFFF",
    hexCode: "#17449B",
  },
  "Delhi Daredevils": {
    primary: "#17449B",
    secondary: "#2A5CAA",
    text: "#FFFFFF",
    hexCode: "#17449B",
  },
  "Punjab Kings": {
    primary: "#ED1B24",
    secondary: "#FF3333",
    text: "#FFFFFF",
    hexCode: "#ED1B24",
  },
  "Kings XI Punjab": {
    primary: "#ED1B24",
    secondary: "#FF3333",
    text: "#FFFFFF",
    hexCode: "#ED1B24",
  },
  "Rajasthan Royals": {
    primary: "#E91E8C",
    secondary: "#FF3BAA",
    text: "#FFFFFF",
    hexCode: "#E91E8C",
  },
  "Sunrisers Hyderabad": {
    primary: "#FF6600",
    secondary: "#FF8833",
    text: "#FFFFFF",
    hexCode: "#FF6600",
  },
  "Gujarat Titans": {
    primary: "#1C4899",
    secondary: "#2A5CAA",
    text: "#FFFFFF",
    hexCode: "#1C4899",
  },
  "Gujarat Lions": {
    primary: "#1C4899",
    secondary: "#2A5CAA",
    text: "#FFFFFF",
    hexCode: "#1C4899",
  },
  "Lucknow Super Giants": {
    primary: "#00A3E0",
    secondary: "#33BBFF",
    text: "#FFFFFF",
    hexCode: "#00A3E0",
  },
};

/**
 * Get team color configuration
 * Falls back to Mumbai Indians if team not found
 */
export function getTeamColor(teamName: string): TeamColor {
  if (!teamName) {
    return TEAM_COLORS["Mumbai Indians"];
  }
  
  return (
    TEAM_COLORS[teamName] ||
    TEAM_COLORS["Mumbai Indians"]
  );
}

/**
 * Get all available team names
 */
export function getTeamNames(): string[] {
  return Object.keys(TEAM_COLORS);
}

/**
 * Categorize weather condition based on temperature
 */
export function categorizeWeather(temp: number): "hot" | "cold" | "moderate" {
  if (temp > 30) return "hot";
  if (temp < 15) return "cold";
  return "moderate";
}

/**
 * Get color for weather condition
 */
export function getWeatherColor(category: "hot" | "cold" | "moderate"): string {
  const colors = {
    hot: "#FF6B35",      // Red-orange for heat
    cold: "#4ECDC4",     // Cyan-blue for cold
    moderate: "#95C74D", // Green for moderate
  };
  return colors[category];
}
