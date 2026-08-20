import sys
import time
import socket
import uvicorn
from loguru import logger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apis import api_router
from util.data_util import config_manager
import os

def logger_init():
    if not os.path.exists("./log/"):
        os.mkdir("./log/")
    logger.add("./log/log.log", format="{time} {level} {message}", rotation="3d", encoding="utf-8", level="INFO", colorize=True)
    logger.add(sys.stdout, format="{time} {level} {message}", level="INFO", colorize=True)
app = FastAPI(title="桌面天气", version="1.1.0")
# FastAPI跨域中间件
app.add_middleware(CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router)


if __name__ == "__main__":
    # 初始化ConfigManager（加载配置到内存）
    logger_init()
    config = config_manager.get_config()
    port = config["app_data"]["port"]
    print(port)
    uvicorn.run(app, host="0.0.0.0", port=port, reload=False)