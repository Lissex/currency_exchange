class APIError(Exception):
    """Base exception for API errors"""
    pass

class APIConnectionError(APIError):
    """Connection error to external API"""
    pass

class APIResponseError(APIError):
    """Invalid response from API"""
    pass

class CurrencyNotFoundError(Exception):
    """Currency not found in repository"""
    pass