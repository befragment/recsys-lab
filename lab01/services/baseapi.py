from abc import ABC, abstractmethod
from datetime import date

import httpx

from core.schemas import DayForecast

class BaseWeatherAPIService(ABC): 

    def __init__(self, base_api_url: str, client: httpx.AsyncClient):
        self.base_api_url = base_api_url
        self.client = client(base_url=base_api_url)

    def __str__(self):
        return f"{self.__class__.__name__}(url={self.base_api_url})"

    @abstractmethod
    async def get_weather(self, lat: float, lon: float, day: date) -> DayForecast:
        raise NotImplementedError