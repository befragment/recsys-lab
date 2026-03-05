from datetime import date
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class HourPoint(BaseModel):
    time_utc: str = Field(..., description="ISO8601 UTC, например '2025-10-06T11:00:00Z'")
    temp_c: Optional[float] = Field(None, description="Температура, °C")
    rh_percent: Optional[float] = Field(None, description="Относительная влажность, %")
    precip_mm: Optional[float] = Field(None, description="Осадки за час, мм")
    wind_speed_ms: Optional[float] = Field(None, description="Скорость ветра, м/с")
    wind_dir_deg: Optional[float] = Field(None, description="Направление ветра, градусы (откуда дует)")
    pressure_hpa: Optional[float] = Field(None, description="Давление на уровне моря, hPa")
    source: str = Field(..., description="Идентификатор источника: 'open-meteo' | 'met-no'")

    model_config = ConfigDict(extra="ignore")


class DayForecast(BaseModel):
    provider: str
    latitude: float
    longitude: float
    day_utc: date
    hours: List[HourPoint]