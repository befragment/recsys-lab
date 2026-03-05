from services.baseapi import BaseWeatherAPIService
from core.schemas import DayForecast
from core.config import settings
from datetime import date
from typing import List, Sequence
from core.schemas import HourPoint
from core.utils import _safe_idx_float, _iso_to_utc_z, _is_6h_mark, _today_utc


class OpenMeteoService(BaseWeatherAPIService):
    def __init__(self, base_api_url: str, client):
        super().__init__(base_api_url, client)
        self.HOURLY = settings.OPENMETEO_HOURLY
        self.FORECAST_BASE = settings.OPENMETEO_FORECAST_BASE
        self.FORECAST_PATH = settings.OPENMETEO_FORECAST_PATH
        self.ARCHIVE_BASE = settings.OPENMETEO_ARCHIVE_BASE
        self.ARCHIVE_PATH = settings.OPENMETEO_ARCHIVE_PATH

    async def get_weather(self, lat: float, lon: float, day: date) -> DayForecast:
        is_future_or_today = day >= _today_utc()
        base = self.FORECAST_BASE if is_future_or_today else self.ARCHIVE_BASE
        path = self.FORECAST_PATH if is_future_or_today else self.ARCHIVE_PATH
        url  = f"{base}{path}"   

        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": self.HOURLY,
            "start_date": day.isoformat(),
            "end_date": day.isoformat(),
            "timezone": "UTC",
        }
        r = await self.client.get(url, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()

        hourly = data.get("hourly", {})
        times = hourly.get("time") or []
        t  = hourly.get("temperature_2m") or []
        rh = hourly.get("relative_humidity_2m") or []
        pr = hourly.get("precipitation") or []
        ws = hourly.get("wind_speed_10m") or []
        wd = hourly.get("wind_direction_10m") or []
        sp = hourly.get("surface_pressure") or []

        hours_all = []
        for i, ts in enumerate(times):
            ts_z = _iso_to_utc_z(ts)     # из предыдущего ответа
            hp = HourPoint(
                time_utc=ts_z,
                temp_c=_safe_idx_float(t, i),
                rh_percent=_safe_idx_float(rh, i),
                precip_mm=_safe_idx_float(pr, i),
                wind_speed_ms=_safe_idx_float(ws, i),
                wind_dir_deg=_safe_idx_float(wd, i),
                pressure_hpa=_safe_idx_float(sp, i),
                source="open-meteo",
            )
            hours_all.append(hp)

        hours_6h = [hp for hp in hours_all if _is_6h_mark(hp.time_utc)]  # 00/06/12/18 UTC
        return DayForecast(provider="open-meteo", latitude=lat, longitude=lon, day_utc=day, hours=hours_6h)