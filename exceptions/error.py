class ConfigError(Exception):
    """
    配置文件错误异常
    """
    def __init__(self, message: str):
        super().__init__(message)
