from typing import Annotated

import httpx
from fastapi import APIRouter
from fastapi.params import Header
from loguru import logger

from models.base_data import Message, City
from util.data_util import add_city_config, remove_city_config, get_all_config_cities, config_manager,system_data_manager
from util.jwt_util import generate_jwt, check_jwt

TIMEOUT=system_data_manager.get_timeout()
city_api = APIRouter(prefix="/city")
city_client=httpx.AsyncClient(timeout=TIMEOUT)

@city_api.post("/search/{city_name}")
@logger.catch
async def search_city(city_name: str, token: Annotated[str, Header()]) -> Message:
    weather_config = config_manager.get_weather_config()
    api_host = weather_config.get("api_host", "")
    url = f"https://{api_host}/geo/v2/city/lookup?location={city_name}&lang=zh-hans"
    try:
        check_jwt(token)
    except Exception as e:
        return Message(code=401, msg=str(e), data=None)
    headers = {
        "Authorization": f"Bearer {token}"
    }
    response = await city_client.get(url, headers=headers)
    try:
        if response.status_code != 200:
            return Message(code=response.status_code, msg=response.text, data=None)
        else:
            json_data = response.json()
            location = json_data["location"]
            cities = []
            for item in location:
                city = City(id=None, hf_id=item["id"], name=item["name"],
                            country=item["country"], adm2=item["adm2"], adm1=item["adm1"])
                cities.append(city)
            # return Message(code=response.status_code, msg=f"success", data=cities)
            msg=Message(code=response.status_code, msg=f"success", data=cities)
            msg.to_log("INFO")
            return msg
    except httpx.TimeoutException as te:
        msg=Message(code=408, msg=f"请求API超时。原因：{te}", data=None)
        msg.to_log("INFO")
        return msg
    except Exception as e:
        msg=Message(code=500, msg=f"获取城市信息失败，原因：{e}", data=None)
        msg.to_log("INFO")
        return msg
    


@city_api.post("/add")
@logger.catch
async def add_city_data(city: City) -> Message:
    try:
        add_city_config(city)
        return Message(code=200, msg="添加成功", data=city)
    except Exception as e:
        return Message(code=500, msg=str(e), data=None)
@city_api.delete("/remove/{id}")
@logger.catch
async def remove_city_data(id: int) -> Message:
    try:
        remove_city_config(id)
        return Message(code=200, msg="删除成功", data=None)
    except Exception as e:
        return Message(code=500, msg=str(e), data=None)


@city_api.get("/all")
async def get_all_cities() -> Message:
    try:
        cities = get_all_config_cities()
        return Message(code=200, msg="success", data=cities)
    except Exception as e:
        return Message(code=500, msg=str(e), data=None)