import logging

import allure
from selenium.common.exceptions import (
    NoAlertPresentException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from ..utils.data_loader import load_config
from ..utils.time_utils import get_time_str

logger = logging.getLogger(__name__)
_DEFAULT_TIMEOUT: int = int(load_config().get("timeout", 25))


class WebActionError(Exception):
    """Web 操作失敗，包含定位器與底層 Selenium 例外資訊。"""


class Web:
    """Selenium WebDriver 操作的底層封裝。

    統一處理 Explicit Wait、StaleElement 自動重試、例外包裝與日誌紀錄；
    所有頁面操作皆組合此類別，不應直接在測試案例中使用。
    """

    def __init__(self, driver: WebDriver, timeout: int = _DEFAULT_TIMEOUT) -> None:
        self.driver = driver
        self.timeout = timeout

    def _wait(
        self,
        timeout: int | None = None,
        *,
        ignore_stale: bool = False,
    ) -> WebDriverWait[WebDriver]:
        """建立標準 WebDriverWait，需要時自動忽略 StaleElementReferenceException 以取代固定秒數重試。"""
        actual_timeout = self.timeout if timeout is None else timeout
        ignored = (StaleElementReferenceException,) if ignore_stale else ()
        return WebDriverWait(
            self.driver,
            actual_timeout,
            ignored_exceptions=ignored,
        )

    # ── 頁面導覽 ──────────────────────────────────────────────────────────────

    def get(self, url: str) -> None:
        """前往指定網址。"""
        try:
            self.driver.get(url)
            logger.info(f"get '{url}' — Success")
        except WebDriverException as e:
            raise WebActionError(f"url = {url}，{e}") from e

    def current_url(self) -> str:
        """取得當前頁面網址。"""
        url = self.driver.current_url
        logger.info(f"current_url = {url}")
        return url

    def refresh(self) -> None:
        """重新整理當前頁面。"""
        try:
            self.driver.refresh()
            logger.info("refresh — Success")
        except WebDriverException as e:
            raise WebActionError(f"refresh failed，{e}") from e

    # ── 元素互動 ──────────────────────────────────────────────────────────────

    def find_visible(self, located: str, timeout: int | None = None) -> WebElement:
        """等待並回傳可見的 WebElement（供後續檢查其 staleness 等進階同步使用）。"""
        try:
            return self._wait(timeout).until(
                EC.visibility_of_element_located((By.XPATH, located))
            )
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def wait_until_stale(self, element: WebElement, timeout: int | None = None) -> None:
        """等待舊 DOM 元素失效，確保非同步 AJAX 列表刷新已完成。"""
        try:
            self._wait(timeout).until(EC.staleness_of(element))
            logger.debug("wait_until_stale — DOM 已刷新")
        except WebDriverException as e:
            raise WebActionError(f"wait_until_stale 逾時，{e}") from e

    def click(self, located: str) -> None:
        """等待元素可點擊後執行點擊；若遇 DOM 瞬間重繪則由 WebDriverWait 自動重試。"""

        def _click_when_clickable(driver: WebDriver) -> bool:
            elem = EC.element_to_be_clickable((By.XPATH, located))(driver)
            if not elem:
                return False
            elem.click()
            return True

        try:
            self._wait(ignore_stale=True).until(_click_when_clickable)
            logger.info(f"click '{located}' — Success")
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def send_keys(self, located: str, keys: str) -> None:
        """等待輸入框可互動後輸入文字。"""

        def _send_when_clickable(driver: WebDriver) -> bool:
            elem = EC.element_to_be_clickable((By.XPATH, located))(driver)
            if not elem:
                return False
            elem.send_keys(keys)
            return True

        try:
            self._wait(ignore_stale=True).until(_send_when_clickable)
            logger.info(f"send_keys '{located}' — Success")
            logger.debug(f"keys = {keys}")
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def clear(self, located: str) -> None:
        """跨平台清空輸入框內容（不使用作業系統綁定的快捷鍵）。"""

        def _clear_when_clickable(driver: WebDriver) -> bool:
            elem = EC.element_to_be_clickable((By.XPATH, located))(driver)
            if not elem:
                return False
            elem.clear()
            return True

        try:
            self._wait(ignore_stale=True).until(_clear_when_clickable)
            logger.info(f"clear '{located}' — Success")
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    # ── 讀取元素與狀態判斷 ────────────────────────────────────────────────────

    def text(self, located: str) -> str:
        """等待元素可見後讀取其文字內容。"""

        def _read_when_visible(driver: WebDriver) -> tuple[str] | bool:
            elem = EC.visibility_of_element_located((By.XPATH, located))(driver)
            if not elem:
                return False
            # 以單元素 tuple 包裝，避免可見元素的空字串被 WebDriverWait 視為未就緒而逾時
            return (elem.text,)

        try:
            result = self._wait(ignore_stale=True).until(_read_when_visible)
            assert isinstance(result, tuple)
            value = result[0]
            logger.info(f"text '{located}' — Success")
            logger.debug(f"text = {value}")
            return value
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def is_displayed(self, located: str, timeout: int | None = None) -> bool:
        """判斷元素是否在指定時間內顯示；逾時回傳 False，其他異常往上拋。"""
        try:
            self._wait(timeout).until(
                EC.visibility_of_element_located((By.XPATH, located))
            )
            logger.debug(f"is_displayed '{located}' ? True")
            return True
        except TimeoutException:
            logger.debug(f"is_displayed '{located}' ? False")
            return False
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def is_invisible(self, located: str, timeout: int | None = None) -> bool:
        """等待元素消失；逾時（元素仍可見）回傳 False。"""
        try:
            invisible = bool(
                self._wait(timeout).until(
                    EC.invisibility_of_element_located((By.XPATH, located))
                )
            )
            logger.debug(f"is_invisible '{located}' ? {invisible}")
            return invisible
        except TimeoutException:
            logger.debug(f"is_invisible '{located}' ? False (timeout)")
            return False
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    # ── Alert 處理 ────────────────────────────────────────────────────────────

    def accept_alert(self) -> None:
        """等待並接受瀏覽器原生 Alert。"""
        try:
            alert = self._wait().until(EC.alert_is_present())
            alert.accept()
            logger.info("accept_alert — Success")
        except WebDriverException as e:
            raise WebActionError(f"accept_alert failed，{e}") from e

    def dismiss_alert(self) -> None:
        """等待並關閉（取消）瀏覽器原生 Alert。"""
        try:
            alert = self._wait().until(EC.alert_is_present())
            alert.dismiss()
            logger.info("dismiss_alert — Success")
        except WebDriverException as e:
            raise WebActionError(f"dismiss_alert failed，{e}") from e

    def get_alert_text(self, timeout: int | None = None) -> str:
        """等待並讀取 Alert 文字後自動接受，避免殘留彈窗阻塞後續操作或截圖。"""
        alert = self._wait(timeout).until(EC.alert_is_present())
        text = alert.text
        alert.accept()
        logger.info("get_alert_text — Success")
        logger.debug(f"alert text = {text}")
        return text

    # ── 截圖 ──────────────────────────────────────────────────────────────────

    def screenshot(self, name: str) -> None:
        """擷取當前畫面並附加至 Allure 報告；若有未關閉的 Alert 先記錄並關閉以免截圖失敗。"""
        try:
            try:
                alert = self.driver.switch_to.alert
                alert_text = alert.text
                allure.attach(
                    alert_text,
                    name=f"{name}_unhandled_alert",
                    attachment_type=allure.attachment_type.TEXT,
                )
                alert.accept()
                logger.warning(f"screenshot 前偵測到未關閉 Alert：{alert_text}")
            except NoAlertPresentException:
                pass

            self._wait().until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            image_name = f"{name}{get_time_str()}"
            allure.attach(
                self.driver.get_screenshot_as_png(),
                name=image_name,
                attachment_type=allure.attachment_type.PNG,
            )
            logger.info(f"screenshot '{image_name}' — Success")
        except WebDriverException as e:
            raise WebActionError(f"name = {name}，{e}") from e
