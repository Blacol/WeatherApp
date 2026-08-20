from typing import Annotated

import httpx
from fastapi import APIRouter, Path, Header
from loguru import logger

from models.base_data import Message, NowWeather, HourlyWeather, DailyWeather
from util.data_util import config_manager,compare_temp,system_data_manager
from util.jwt_util import check_jwt
TIMEOUT=system_data_manager.get_timeout()
weather_api = APIRouter(prefix="/weather")
weather_client=httpx.AsyncClient(timeout=TIMEOUT)

@weather_api.post("/now/{city_id}")
@logger.catch
async def get_weather_now(city_id: str, token: Annotated[str, Header(description="JWT Token")]) -> Message:
    if not check_jwt(token):

        return Message(code=401, msg="Token失效", data=None)
    try:
        weather_config = config_manager.get_weather_config()
        api_host = weather_config.get("api_host", "")
        url = f"https://{api_host}/v7/weather/now?location={city_id}&lang=zh-hans"
        headers = {
            "Authorization": f"Bearer {token}"
        }
        response = await weather_client.get(url, headers=headers)
        if response.status_code != 200:
            msg=Message(code=response.status_code, msg=response.text, data=None)
            msg.to_log("INFO")
            return msg
        else:
            json_data = response.json()
            now = json_data["now"]
            now_weather = NowWeather(obs_time=now["obsTime"], temp=now["temp"], icon=now["icon"], text=now["text"],
                                     wind_dir=now["windDir"], wind_scale=now["windScale"],
                                     wind_360=now["wind360"], wind_speed=now["windSpeed"],
                                     humidity=now["humidity"], vis=now["vis"], feelsLike=now["feelsLike"])
            icon,value,text=compare_temp(now_weather.temp,now_weather.feelsLike)
            now_weather.feelsLikeIcon=icon
            now_weather.feelsLikeDelta=value
            now_weather.feelsLikeText=text
            msg=Message(code=response.status_code, msg=f"获取即时天气成功！时间:{now_weather.obs_time}，城市：{city_id}", data=now_weather)
            msg.to_log("INFO")
            return msg
    except httpx.TimeoutException as te:
        msg=Message(code=408, msg="获取即时天气失败！连接超时。", data=None)
        msg.to_log("ERROR")
        return msg
    except Exception as e:
        msg=Message(code=500, msg=str(e), data=None)
        msg.to_log("ERROR")
        return msg


@weather_api.post("/hourly/{city_id}/{hour}")
@logger.catch
async def get_weather_hourly(city_id: str, token: Annotated[str, Header(description="JWT Token")],
                             hour: Annotated[int, Path(ge=1, le=24)]) -> Message:
    """
    获取城市未来hour小时的天气
    :param city_id: 城市ID
    :param token: token
    :param hour: 小时数，最多不超过24h，至少1小时
    :return: 未来hour小时的天气列表
    """
    if not check_jwt(token):
        return Message(code=401, msg="Token失效", data=None)
    if hour > 24:
        return Message(code=400, msg="hour不能超过24h", data=None)
    try:
        weather_config = config_manager.get_weather_config()
        api_host = weather_config.get("api_host", "")
        url = f"https://{api_host}/v7/weather/24h?location={city_id}&lang=zh-hans"
        headers = {
            "Authorization": f"Bearer {token}"
        }
        response = await weather_client.get(url, headers=headers)
        if response.status_code != 200:
            msg=Message(code=response.status_code, msg=response.text, data=None)
            msg.to_log("INFO")
            return msg
        else:
            json_data = response.json()
            now = json_data["hourly"]
            hourly = []
            hour_index = 0
            for hw in now:
                now_weather = HourlyWeather(fx_time=hw["fxTime"], temp=hw["temp"], icon=hw["icon"], text=hw["text"],
                                            wind_dir=hw["windDir"], wind_scale=hw["windScale"],
                                            wind_360=hw["wind360"], wind_speed=hw["windSpeed"],
                                            humidity=hw["humidity"], feelsLike=0, obs_time="", vis=0)
                hourly.append(now_weather)
                hour_index += 1
                if hour_index >= hour:
                    break
            msg=Message(code=response.status_code, msg=f"获取小时天气成功！时间:{hour}h，城市：{city_id}", data=hourly)
            msg.to_log("INFO")
            return msg
    except httpx.TimeoutException as te:
        msg=Message(code=408, msg="获取小时天气失败！连接超时。", data=None)
        msg.to_log("ERROR")
        return msg
    except Exception as e:
        msg=Message(code=500, msg=str(e), data=None)
        msg.to_log("ERROR")
        return msg


@weather_api.post("/daily/{city_id}/{day}")
@logger.catch
async def get_weather_daily(city_id: str, token: Annotated[str, Header(description="JWT Token")],
                            day: Annotated[int, Path(ge=1, le=15)]) -> Message:
    """
    获取城市未来day天的天气
    :param city_id: 城市ID
    :param token: token
    :param day: 天数，最多不超过15天，至少1天
    :return: 未来day天的天气列表
    """
    if not check_jwt(token):
        return Message(code=401, msg="Token失效", data=None)
    if day > 15:
        return Message(code=400, msg="day不能超过15d", data=None)
    try:
        weather_config = config_manager.get_weather_config()
        api_host = weather_config.get("api_host", "")
        url = f"https://{api_host}/v7/weather/15d?location={city_id}&lang=zh-hans"
        headers = {
            "Authorization": f"Bearer {token}"
        }
        response = await weather_client.get(url, headers=headers)
        if response.status_code != 200:
            msg=Message(code=response.status_code, msg=response.text, data=None)
            msg.to_log("INFO")
            return msg
        else:
            json_data = response.json()
            now = json_data["daily"]
            daily = []
            day_index = 0
            for hw in now:
                now_weather = DailyWeather(fx_date=hw["fxDate"], sun_rise=hw["sunrise"], sun_set=hw["sunset"],
                                           temp_max=hw["tempMax"], temp_min=hw["tempMin"], icon_day=hw["iconDay"],
                                           icon_night=hw["iconNight"],
                                           text_day=hw["textDay"], text_night=hw["textNight"],
                                           wind_scale_day=hw["windScaleDay"],wind_scale_night=hw["windScaleNight"])
                daily.append(now_weather)
                day_index += 1
                if day_index >= day:
                    break
            msg=Message(code=response.status_code, msg=f"获取日天气成功！时间:{day}d，城市：{city_id}", data=daily)
            msg.to_log("INFO")
            return msg
    except httpx.TimeoutException as te:
        msg=Message(code=408, msg="获取日天气失败！连接超时。", data=None)
        msg.to_log("ERROR")
        return msg
    except Exception as e:
        msg=Message(code=500, msg=str(e), data=None)
        msg.to_log("ERROR")
        return msg