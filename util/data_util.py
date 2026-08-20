import json
import threading

import toml
from loguru import logger

from models.base_data import City
from util import city_data


class ConfigManager:
    """配置管理单例类"""
    _instance = None
    _lock = threading.Lock()
    _config: dict = None
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._load_config()
        return cls._instance
    
    def _load_config(self):
        """从文件加载配置到内存"""
        config = toml.load("config.toml")
        self._config = {
            "app_data": config.get("app_config", {}),
            "weather_data": config.get("weather_provider", {})
        }
        logger.info("配置已加载到内存")
    
    def get_config(self) -> dict:
        """获取完整配置"""
        return self._config
    
    def get_weather_config(self) -> dict:
        """获取weather_provider配置"""
        return self._config.get("weather_data", {})
    
    def get_app_config(self) -> dict:
        """获取app_config配置"""
        return self._config.get("app_data", {})
    
    def update_config(self, weather_config: dict) -> None:
        """更新配置（内存+文件）"""
        self._config["weather_data"] = weather_config
        # 写入文件
        with open("config.toml", "w", encoding="utf8") as f:
            toml.dump({
                "app_config": self._config["app_data"],
                "weather_provider": weather_config
            }, f)
        logger.info("配置已更新")
    
    def reload(self) -> None:
        """重新从文件加载配置"""
        self._load_config()
class SystemDataManager():
    _instance=None
    _timeout_time=10.0
    def __new__(cls):
        if cls._instance is None:
            cls._instance=super().__new__(cls)
        return cls._instance
    def _set_timeout(self,second:float):
        self._timeout_time=second
    def set_timeout(self,second):
        self._set_timeout(second)
    def get_timeout(self):
        return self._timeout_time


# 全局单例实例
config_manager = ConfigManager()
system_data_manager=SystemDataManager()

def is_same(city: City):
    for c in city_data:
        js = json.loads(c)
        if js["hf_id"] == city.hf_id:
            return True
    return False


def add_city_config(city: City):
    if len(city_data) == 0:
        last_index = 1
    else:
        dic = json.loads(city_data[-1])
        last_index = dic["id"] + 1
    if is_same(city):
        logger.info(f"城市{city.name}已存在")
        raise ValueError(f"城市{city.name}已存在")
    else:
        city.id = last_index
        city_data.append(city.model_dump_json())
        logger.info(f"城市{city.name}添加成功")
        with open("city.toml", "w", encoding="utf8") as f:
            toml.dump({"data": city_data}, f)


def remove_city_config(id: int):
    for c in city_data:
        js = json.loads(c)
        if js["id"] == id:
            city_data.remove(c)
            with open("city.toml", "w", encoding="utf8") as f:
                toml.dump({"data": city_data}, f)
                logger.info(f"城市{js['name']}删除成功")
            break
    else:
        logger.error(f"Id为{id}的城市不存在")
        raise ValueError(f"Id为{id}的城市不存在")


def get_all_config_cities():
    data = []
    for c in city_data:
        js = json.loads(c)
        data.append(js)
    return data


def get_config():
    """获取完整配置（兼容旧代码）"""
    return config_manager.get_config()

def compare_temp(now_temp,feel_temp):
    delta=now_temp-feel_temp
    if delta<-3:
        return ["circle-up",abs(delta),"感觉更热"]
    elif delta>3:
        return ["circle-down",abs(delta),"感觉更凉爽"]
    else:
        return ["circle-minus",abs(delta),"与当前温度相当"]