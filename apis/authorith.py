from fastapi import APIRouter

from util.jwt_util import generate_jwt,check_jwt

auth_api=APIRouter(prefix="/auth")
@auth_api.post("/get_token",description="获取Token以向和风天气进行请求。")
def get_token()->dict:
    token=generate_jwt()
    return {"token": token}
@auth_api.post("/check",description="校验Token是否有效。")
def check_token(token:str)->dict:
    token=check_jwt(token)
    return {"result":token}