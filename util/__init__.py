import os

import toml

if not os.path.exists("config.toml"):
    with open("config.example.toml", "r", encoding='utf8') as f:
        content = f.read()
    with open("config.toml", "w", encoding='utf8') as f:
        f.write(content)
if not os.path.exists("city.toml"):
    with open("city.toml", "w", encoding='utf8') as f:
        f.write("data=[]")
city_data:list=toml.load("city.toml")["data"]
