import toml
from fastapi import FastAPI, APIRouter

from apis.authorith import auth_api
from apis.city import city_api
from apis.config import config_api
from apis.weather import weather_api

api_router=APIRouter(prefix="/api")
api_router.include_router(city_api,tags=["城市"])
api_router.include_router(auth_api,tags=["认证"])
api_router.include_router(weather_api,tags=["天气"])
api_router.include_router(config_api,tags=["配置"])
