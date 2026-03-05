import httpx

from services.openmeteoapi import OpenMeteoService
from services.metnorwayapi import MetNorwayService

async def get_open_meteo() -> OpenMeteoService:
    # один клиент на всё приложение
    return OpenMeteoService("https://api.open-meteo.com", httpx.AsyncClient)

async def get_met_no() -> MetNorwayService:
    return MetNorwayService("https://api.met.no", httpx.AsyncClient, "smth/1.0 ayobtich@sobaka.com")
