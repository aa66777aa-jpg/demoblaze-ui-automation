import time


def get_time_str() -> str:
    """取得當前日期字串，格式：_YYYY-MM-DD"""
    return time.strftime(r"_%Y-%m-%d")
