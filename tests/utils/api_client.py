import requests

_session = requests.Session()


def check_status_code(url: str, timeout: int = 5) -> int:
    """發送 GET 請求並回傳 HTTP 狀態碼"""
    return _session.get(url, timeout=timeout).status_code
