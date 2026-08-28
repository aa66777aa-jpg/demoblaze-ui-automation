import logging
import time

import allure
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from ..utils.time_utils import get_time_str

logger = logging.getLogger(__name__)


class WebActionError(Exception):
    """Web 操作失敗，包含定位器與底層 Selenium 例外資訊。"""


class Web:
    """Selenium WebDriver 操作的底層封裝。
    所有頁面操作皆繼承或組合此類別，不應直接在測試案例中使用。
    """

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.timeout = 10

    # ── 頁面導覽 ──────────────────────────────────────────────────────────────

    def Get(self, url: str) -> None:
        """跳轉頁面"""
        self.driver.get(url)
        logger.info(f"Get {url} — Success")

    def current_url(self) -> str:
        """取得當前頁面網址"""
        url = self.driver.current_url
        logger.info(f"current_url = {url}")
        return url

    def Refresh(self) -> None:
        """重新整理頁面"""
        self.driver.refresh()
        logger.info("Refresh — Success")

    def Back(self) -> None:
        """上一頁"""
        self.driver.back()
        logger.info("Back — Success")

    def Forward(self) -> None:
        """下一頁"""
        self.driver.forward()
        logger.info("Forward — Success")

    # ── 視窗 / Frame 切換 ─────────────────────────────────────────────────────

    def Switch_to_window(self, index: int) -> None:
        """切換 window（以索引指定）"""
        try:
            handles = self.driver.window_handles
            logger.debug(f"window_handles = {handles}")
            self.driver.switch_to.window(handles[index])
            logger.info(f"Switch_to_window [{index}] — Success")
        except IndexError as e:
            raise WebActionError(
                f"Switch_to_window: index={index} 超出範圍，目前視窗數={len(self.driver.window_handles)}"
            ) from e
        except WebDriverException as e:
            raise WebActionError(f"Switch_to_window [{index}]，{e}") from e

    def Switch_to_frame(self, id_or_name: str) -> None:
        """切換 frame"""
        self.driver.switch_to.frame(id_or_name)
        logger.info(f"Switch_to_frame '{id_or_name}' — Success")

    def Switch_to_default_content(self) -> None:
        """切回 default_content"""
        self.driver.switch_to.default_content()
        logger.info("Switch_to_default_content — Success")

    # ── 元素互動 ──────────────────────────────────────────────────────────────

    def Click(self, located: str) -> None:
        """點擊（可點擊狀態，含 StaleElement 自動重試）"""
        try:
            for attempt in range(3):
                try:
                    WebDriverWait(self.driver, self.timeout).until(
                        EC.element_to_be_clickable((By.XPATH, located))
                    ).click()
                    logger.info(f"Click '{located}' — Success")
                    return
                except StaleElementReferenceException:
                    if attempt == 2:
                        raise
                    time.sleep(0.5)
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def Send_keys(self, located: str, keys: str) -> None:
        """輸入文字（等待可點擊）"""
        try:
            WebDriverWait(self.driver, self.timeout).until(
                EC.element_to_be_clickable((By.XPATH, located))
            ).send_keys(keys)
            logger.info(f"Send_keys '{located}' — Success")
            logger.debug(f"keys = {keys}")
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def Click_presence(self, located: str) -> None:
        """點擊（元素存在於 DOM 即可，不一定可見）"""
        try:
            WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((By.XPATH, located))
            ).click()
            logger.info(f"Click_presence '{located}' — Success")
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def Send_keys_presence(self, located: str, keys: str) -> None:
        """輸入文字（元素存在於 DOM 即可）"""
        try:
            WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((By.XPATH, located))
            ).send_keys(keys)
            logger.info(f"Send_keys_presence '{located}' — Success")
            logger.debug(f"keys = {keys}")
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def Delete(self, located: str) -> None:
        """清空輸入框內容"""
        try:
            WebDriverWait(self.driver, self.timeout).until(
                EC.element_to_be_clickable((By.XPATH, located))
            ).send_keys(Keys.CONTROL + "a" + Keys.DELETE)
            logger.info(f"Delete '{located}' — Success")
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def Execute_script(self, script: str) -> object:
        """讓瀏覽器執行 JavaScript 指令"""
        try:
            value = self.driver.execute_script(script)
            logger.debug(f"script = {script}，value = {value} — Execute_script Success")
            return value
        except WebDriverException as e:
            raise WebActionError(f"script = {script}，{e}") from e

    # ── 讀取元素 ──────────────────────────────────────────────────────────────

    def Text(self, located: str) -> str:
        """讀取元素文字（等待可見）"""
        try:
            value = (
                WebDriverWait(self.driver, self.timeout)
                .until(EC.visibility_of_element_located((By.XPATH, located)))
                .text
            )
            logger.info(f"Text '{located}' — Success")
            logger.debug(f"text = {value}")
            return value
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    # ── 元素狀態判斷 ──────────────────────────────────────────────────────────

    def Is_displayed(self, located: str, timeout: None | int = None) -> bool:
        """判斷元素是否顯示；元素不可見或逾時回傳 False，其他例外才往上拋"""
        if timeout is None:
            timeout = self.timeout
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located((By.XPATH, located))
            )
            logger.debug(f"Is_displayed '{located}' ? True")
            return True
        except TimeoutException:
            logger.debug(f"Is_displayed '{located}' ? False")
            return False
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def Is_enabled(self, located: str, timeout: None | int = None) -> bool:
        """判斷元素是否可用；逾時（元素不可見）回傳 False"""
        if timeout is None:
            timeout = self.timeout
        try:
            enabled = (
                WebDriverWait(self.driver, timeout)
                .until(EC.visibility_of_element_located((By.XPATH, located)))
                .is_enabled()
            )
            logger.debug(f"Is_enabled '{located}' ? {enabled}")
            return enabled
        except TimeoutException:
            logger.debug(f"Is_enabled '{located}' ? False (timeout)")
            return False
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def Is_selected(self, located: str, timeout: None | int = None) -> bool:
        """判斷元素是否被選取；逾時（元素不可見）回傳 False"""
        if timeout is None:
            timeout = self.timeout
        try:
            selected = (
                WebDriverWait(self.driver, timeout)
                .until(EC.visibility_of_element_located((By.XPATH, located)))
                .is_selected()
            )
            logger.debug(f"Is_selected '{located}' ? {selected}")
            return selected
        except TimeoutException:
            logger.debug(f"Is_selected '{located}' ? False (timeout)")
            return False
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    def Is_invisible(self, located: str, timeout: None | int = None) -> bool:
        """等待元素消失；逾時（元素仍可見）回傳 False"""
        if timeout is None:
            timeout = self.timeout
        try:
            invisible = bool(
                WebDriverWait(self.driver, timeout).until(
                    EC.invisibility_of_element_located((By.XPATH, located))
                )
            )
            logger.debug(f"Is_invisible '{located}' ? {invisible}")
            return invisible
        except TimeoutException:
            logger.debug(f"Is_invisible '{located}' ? False (timeout)")
            return False
        except WebDriverException as e:
            raise WebActionError(f"located = {located}，{e}") from e

    # ── ActionChains ──────────────────────────────────────────────────────────

    def actions_move_to_element(self, located: str) -> None:
        """將游標移到元素上（hover）"""
        actions = ActionChains(self.driver)
        actions.move_to_element(
            WebDriverWait(self.driver, self.timeout).until(
                EC.visibility_of_element_located((By.XPATH, located))
            )
        )
        actions.perform()

    def actions_click(self, located: str) -> None:
        """移動到元素後點擊"""
        actions = ActionChains(self.driver)
        actions.move_to_element(
            WebDriverWait(self.driver, self.timeout).until(
                EC.element_to_be_clickable((By.XPATH, located))
            )
        )
        actions.click()
        actions.perform()

    # ── Alert 處理 ────────────────────────────────────────────────────────────

    def switch_to_alert_accept(self) -> None:
        """接受 alert"""
        WebDriverWait(self.driver, self.timeout).until(EC.alert_is_present())
        self.driver.switch_to.alert.accept()
        logger.info("switch_to_alert_accept — Success")

    def switch_to_alert_dismiss(self) -> None:
        """拒絕 alert"""
        WebDriverWait(self.driver, self.timeout).until(EC.alert_is_present())
        self.driver.switch_to.alert.dismiss()
        logger.info("switch_to_alert_dismiss — Success")

    def Get_alert_text(self) -> str:
        """取得 alert 文字並自動接受，避免 alert 殘留阻塞後續操作"""
        WebDriverWait(self.driver, self.timeout).until(EC.alert_is_present())
        alert = self.driver.switch_to.alert
        text = alert.text
        alert.accept()
        logger.info("Get_alert_text — Success")
        logger.debug(f"alert text = {text}")
        return text

    # ── 截圖 ──────────────────────────────────────────────────────────────────

    def Screenshot(self, name: str) -> None:
        """截圖並附加至 Allure 報告"""
        try:
            WebDriverWait(self.driver, self.timeout).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            image_name = name + get_time_str()
            allure.attach(
                self.driver.get_screenshot_as_png(),
                name=image_name,
                attachment_type=allure.attachment_type.PNG,
            )
            logger.info(f"Screenshot '{image_name}' — Success")
        except WebDriverException as e:
            raise WebActionError(f"name = {name}，{e}") from e
