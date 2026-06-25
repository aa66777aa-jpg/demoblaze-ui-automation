import time


def get_time_str() -> str:
    """取得當前時間字串，格式：_YYYY-MM-DD_HH-MM-SS"""
    return time.strftime(r"_%Y-%m-%d_%H-%M-%S")
