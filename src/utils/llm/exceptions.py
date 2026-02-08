"""LLM服务异常类"""


class LLMError(Exception):
    """LLM服务基础异常"""
    pass


class ProviderError(LLMError):
    """Provider相关异常"""
    pass


class ProviderNotFoundError(ProviderError):
    """Provider未找到"""
    pass


class ProviderNotEnabledError(ProviderError):
    """Provider未启用"""
    pass


class ConfigurationError(LLMError):
    """配置相关异常"""
    pass


class APIKeyMissingError(ConfigurationError):
    """API密钥缺失"""
    pass


class ModelNotSupportedError(LLMError):
    """模型不支持"""
    pass


class APIRequestError(LLMError):
    """API请求失败"""
    pass


class RateLimitError(APIRequestError):
    """API速率限制"""
    pass


class TokenLimitError(APIRequestError):
    """Token超限"""
    pass
