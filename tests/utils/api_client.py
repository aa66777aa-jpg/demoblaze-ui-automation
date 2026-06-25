import logging
import requests

_session = requests.Session()


def check_status_code(url: str, timeout: int = 5) -> int:
    """發送 GET 請求並回傳 HTTP 狀態碼；連線失敗時回傳 0"""
    try:
        return _session.get(url, timeout=timeout).status_code
    except requests.RequestException as e:
        logging.warning(f"check_status_code failed for {url}: {e}")
        return 0
