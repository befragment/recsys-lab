from fastapi import APIRouter, Depends
from datetime import date
from services import OpenMeteoService, MetNorwayService
from dependencies.services import get_open_meteo, get_met_no

router = APIRouter(prefix="/weather", tags=["weather"])

@router.get("/open-meteo")
async def weather_open_meteo(
    lat: float, 
    lon: float, 
    day: date, 
    svc: OpenMeteoService = Depends(get_open_meteo)
):
    return await svc.get_weather(lat, lon, day)

@router.get("/met-no")
async def weather_met_no(
    lat: float,
    lon: float,
    day: date, 
    svc: MetNorwayService = Depends(get_met_no)
):
    return await svc.get_weather(lat, lon, day)