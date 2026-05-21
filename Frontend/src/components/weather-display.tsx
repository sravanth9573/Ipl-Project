export function WeatherDisplay({ weather }: any) {
  if (!weather) return null;

  const temp = Math.round(weather.temperature || 0);

  const getCondition = () => {
    if (temp >= 35) return "Hot 🔥";
    if (temp <= 20) return "Cold ❄️";
    return "Moderate 🌤";
  };

  return (
    <div className="flex items-center gap-3 bg-muted rounded-lg px-3 py-2">
      <span>🌡 {temp}°C</span>
      <span>{getCondition()}</span>
      <span>{weather.description}</span>
    </div>
  );
}
