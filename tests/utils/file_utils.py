import logging
import os
import shutil

logger = logging.getLogger(__name__)


class FileCleanupError(Exception):
    """刪除下載資料夾失敗。"""


def rmtree_download(path: str) -> None:
    """刪除 download 文件夾，避免檔案堆積"""
    try:
        if os.path.isdir(path):
            shutil.rmtree(path)
            logger.info("rmtree_download — Done！")
        else:
            logger.warning("rmtree_download — 路徑不存在，略過。")
    except OSError as e:
        raise FileCleanupError(f"path = {path}，{e}") from e
