from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # OpenMeteo API settings
    OPENMETEO_FORECAST_BASE: str = "https://api.open-meteo.com"
    OPENMETEO_FORECAST_PATH: str = "/v1/forecast"
    OPENMETEO_ARCHIVE_BASE: str = "https://archive-api.open-meteo.com"
    OPENMETEO_ARCHIVE_PATH: str = "/v1/era5"
    OPENMETEO_HOURLY: str = "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m,surface_pressure"
    
    # MetNorway API settings
    METNORWAY_BASE_URL: str = "https://api.met.no"
    METNORWAY_USER_AGENT: str = "weather-app/1.0 user@example.com"
    METNORWAY_FORECAST_PATH: str = "/weatherapi/locationforecast/2.0/compact"
    
    # Default coordinates (Moscow)
    DEFAULT_LATITUDE: float = 55.7558
    DEFAULT_LONGITUDE: float = 37.6176
 
settings = Settings()