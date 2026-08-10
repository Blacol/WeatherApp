import base64
import json
import time
import jwt
import toml
from cryptography.hazmat.primitives.serialization import load_der_private_key
from cryptography.hazmat.primitives.serialization.base import load_der_public_key
from loguru import logger

from exceptions.error import ConfigError
from util.data_util import config_manager
token_time=5*3600
@logger.catch
def generate_jwt():
    config=config_manager.get_config()
    private_key_base64 = config["weather_data"]["private_key"]
    project_id = config["weather_data"]["project_id"]
    token_id = config["weather_data"]["token_id"]
    if private_key_base64=="" or project_id=="" or token_id=="":
        raise ConfigError("配置文件错误，private_key、project_id、token_id不能为空，请前往设置进行修改。")
    # 将Base64编码的PKCS#8格式私钥转换为Ed25519PrivateKey对象
    private_key_bytes = base64.b64decode(private_key_base64)
    private_key = load_der_private_key(private_key_bytes, password=None)

    payload = {
        'iat': int(time.time()) - 30,
        'exp': int(time.time()) + token_time,
        'sub': project_id
    }
    headers = {
        'kid': token_id
    }
    jwt_token = jwt.encode(payload, private_key, algorithm="EdDSA", headers=headers)
    return jwt_token
@logger.catch
def check_jwt(token:str):
    config=config_manager.get_config()
    public_key_base64 = config["weather_data"]["public_key"]
    public_key_dec=base64.b64decode(public_key_base64)
    public_key=load_der_public_key(public_key_dec)
    if public_key_base64=="":
        raise ConfigError("配置文件错误，public_key不能为空，请前往设置进行修改。")
    try:
        result=jwt.decode(token, public_key, algorithms=["EdDSA"])
        logger.info(f"JWT校验成功！")
        return True
    except jwt.ExpiredSignatureError:
        logger.error("JWT校验失败，token已过期")
        return False
    except jwt.InvalidTokenError:
        logger.error("JWT校验失败，token无效")
        return False
    except Exception as e:
        logger.error(f"JWT校验失败，未知错误：{e}")
        return False

if __name__=="__main__":
    tk=generate_jwt()
    print(tk)