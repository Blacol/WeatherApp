from typing import Any

from pydantic import BaseModel, Field
from loguru import logger

class City(BaseModel):
    id: int|None=Field(description="城市ID")
    hf_id:str=Field(description="和风天气城市ID")
    name:str=Field(description="城市名称")
    country:str=Field(description="国家")
    adm2:str=Field(description="二级行政区域")
    adm1:str=Field(description="一级行政区域")
class NowWeather(BaseModel):
    obs_time:str=Field(description="观测时间")
    temp:int=Field(description="温度")
    feelsLike:int=Field(description="体感温度")
    feelsLikeDelta:int=Field(description="体感温度与当前温度的差值",default=0)
    feelsLikeIcon:str=Field(description="体感温度差值的图标",default="")
    feelsLikeText:str=Field(description="体感温度差值的描述",default="无数据")
    icon:int=Field(description="天气图标")
    text:str=Field(description="天气描述")
    wind_360: int=Field(description="360度风向")
    wind_dir: str=Field(description="风向")
    wind_scale:str=Field(description="风力等级")
    wind_speed:int=Field(description="风速")
    humidity:int=Field(description="相对湿度")
    vis:int=Field(description="能见度")
class DailyWeather(BaseModel):
    fx_date:str=Field(description="日期")
    sun_rise:str=Field(description="日出时间")
    sun_set:str=Field(description="日落时间")
    temp_max:int=Field(description="最高温度")
    temp_min:int=Field(description="最低温度")
    icon_day: int=Field(description="白天天气图标")
    icon_night: int=Field(description="夜间天气图标")
    text_day:str=Field(description="白天天气描述")
    text_night:str=Field(description="夜间天气描述")
    wind_scale_day:str=Field(description="白天风力等级",default="0")
    wind_scale_night:str=Field(description="夜间风力等级",default="0")
class HourlyWeather(NowWeather):
    fx_time:str=Field(description="小时时间")
class Message(BaseModel):
    code:int=Field(description="状态码")
    msg:str=Field(description="提示信息")
    data:Any=Field(description="数据")
    def to_log(self,level):
        match level:
            case "INFO":
                logger.info(self.msg)
            case "ERROR":
                logger.error(self.msg)
            case "DEBUG":
                logger.debug(self.msg)
            case "WARNING":
                logger.warning(self.msg)
    def to_log_additional(self,level,additional:str):
            match level:
                case "INFO":
                    logger.info(self.msg+additional)
                case "ERROR":
                    logger.error(self.msg+additional)
                case "DEBUG":
                    logger.debug(self.msg+additional)
                case "WARNING":
                    logger.warning(self.msg+additional)
class Config(BaseModel):
    api_host :str=Field(description="和风天气API Host")  # 和风天气API Host
    private_key : str=Field(description="和风天气私钥")  # 和风天气私钥
    public_key : str=Field(description="和风天气公钥")  # 和风天气公钥
    project_id : str=Field(description="和风天气项目ID")  # 和风天气项目ID
    token_id : str=Field(description="和风天气密钥ID")  # 和风天气密钥ID
    unit : str=Field(description="单位：m公制，i英制，暂时无效")  # 单位：m公制，i英制
