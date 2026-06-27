import os
import shutil
import logging


def rmtree_download(path: str) -> None:
    """刪除 download 文件夾，避免檔案堆積"""
    try:
        if os.path.isdir(path):
            shutil.rmtree(path)
            logging.info("rmtree_download — Done！")
        else:
            logging.warning("rmtree_download — 路徑不存在，略過。")
    except Exception as e:
        raise Exception(e) from e
