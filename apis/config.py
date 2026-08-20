from fastapi import APIRouter
from loguru import logger
from util.data_util import config_manager
from models.base_data import Message, Config


config_api = APIRouter(prefix="/config")


@config_api.get("/get")
@logger.catch
async def get_config() -> Message:
    config = config_manager.get_config()
    weather_data = config["weather_data"]
    app_data = config["app_data"]
    return Message(code=200, msg="获取成功", data={"app_data": app_data, "weather_data": weather_data})


@config_api.post("/update")
@logger.catch
async def update_config(config: Config):
    config_manager.update_config(config.model_dump())
    return Message(code=200, msg="更新成功", data=None)