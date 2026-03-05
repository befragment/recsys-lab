from typing import List, Sequence, Dict, Any, Optional
from datetime import date

import httpx

from services.baseapi import BaseWeatherAPIService
from core.schemas import HourPoint, DayForecast
from core.config import settings
from core.utils import _opt_float

class MetNorwayService(BaseWeatherAPIService):
    
    def __init__(self, base_api_url: str, client: httpx.AsyncClient, user_agent: str = None):
        super().__init__(base_api_url, client)
        self.user_agent = user_agent or settings.METNORWAY_USER_AGENT
        self.forecast_path = settings.METNORWAY_FORECAST_PATH

    async def get_weather(self, lat: float, lon: float, day: date) -> DayForecast:
        headers = {"User-Agent": self.user_agent}
        params = {"lat": lat, "lon": lon}

        resp = await self.client.get(
            self.forecast_path,
            params=params,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()

        ts: Sequence[Dict[str, Any]] = (data.get("properties", {}).get("timeseries") or [])
        day_prefix = day.isoformat()  # 'YYYY-MM-DD'

        hours: List[HourPoint] = []
        for item in ts:
            t_utc = item.get("time")
            if not (isinstance(t_utc, str) and t_utc.startswith(day_prefix)):
                continue

            inst = ((item.get("data") or {}).get("instant") or {}).get("details") or {}
            next1 = ((item.get("data") or {}).get("next_1_hours") or {}).get("details") or {}

            hours.append(HourPoint(
                time_utc=t_utc,
                temp_c=_opt_float(inst.get("air_temperature")),
                rh_percent=_opt_float(inst.get("relative_humidity")),
                precip_mm=_opt_float(next1.get("precipitation_amount")),  # осадки за ближайший час
                wind_speed_ms=_opt_float(inst.get("wind_speed")),
                wind_dir_deg=_opt_float(inst.get("wind_from_direction")),
                pressure_hpa=_opt_float(inst.get("air_pressure_at_sea_level")),
                source="met-no",
            ))

        return DayForecast(
            provider="met-no",
            latitude=lat,
            longitude=lon,
            day_utc=day,
            hours=hours,
        )