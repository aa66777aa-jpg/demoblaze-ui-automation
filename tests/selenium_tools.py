from typing import Union
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.common.exceptions import StaleElementReferenceException
import allure
import time
import logging
import os
import requests
import yaml
import shutil

session = requests.Session()


def read_yaml(path) -> dict:
    with open(path, encoding="utf-8") as f:
        try:
            data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise Exception(e)
    return data


def LoadData() -> dict:
    """
    測試帳號與參數分別存在不同的 yaml 檔\n
    Data.yaml 會附件於報告中
    """
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        config = read_yaml(os.path.join(base_dir, "config.yaml"))
        located = read_yaml(os.path.join(base_dir, "located.yaml"))
        yaml_data = {"config": config, "located": located}
        return yaml_data
    except Exception as e:
        raise Exception(e)


def GetTimeStr() -> str:
    """取得當前日期"""
    now = time.strftime(r"_%Y-%m-%d")
    return now


def shutil_rmtree_download(path) -> None:
    """刪除 download 文件夾，避免檔案堆積"""
    try:
        if os.path.isdir(path):
            shutil.rmtree(path)
            logging.info("shutil_rmtree_download，Done！")
        else:
            logging.warning("shutil_rmtree_download，Fail！")
    except Exception as e:
        raise Exception(e)


class Web:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.timeout = 10

    def Screenshot(self, name: str):
        """screenshot + Allure"""
        try:
            time.sleep(1)
            image = name + GetTimeStr()
            allure.attach(
                self.driver.get_screenshot_as_png(),
                name=image,
                attachment_type=allure.attachment_type.PNG,
            )
            logging.info(f"{image} - Screenshot Success")
        except Exception as e:
            raise Exception(f"name = {name}，{e}")

    def Get(self, url: str):
        """跳轉頁面"""
        self.driver.get(url)
        logging.info(f"Get {url} Success")

    def current_url(self) -> str:
        """取得當前頁面的網址"""
        current_url = self.driver.current_url
        logging.info(f"{current_url} - current_url Success")
        return current_url

    def Refresh(self):
        """重新整理頁面"""
        self.driver.refresh()
        logging.info("Refresh Success")

    def Back(self):
        """上一頁"""
        self.driver.back()
        logging.info("Back Success")

    def Forward(self):
        """下一頁"""
        self.driver.forward()
        logging.info("Forward Success")

    def Switch_to_window(self, index: int):
        """切換 window"""
        handles = self.driver.window_handles
        logging.warning(handles)
        self.driver.switch_to.window(handles[index])
        logging.info(f"{index} - Switch_to_window Success")

    def Switch_to_frame(self, id_or_name: str):
        """切換 frame"""
        self.driver.switch_to.frame(id_or_name)
        logging.info(f"{id_or_name} - Switch_to_frame Success")

    def Switch_to_default_content(self):
        """切回 default_content"""
        self.driver.switch_to.default_content()
        logging.info("Switch_to_default_content Success")

    def Click(self, located: str):
        """點擊"""
        try:
            for attempt in range(3):
                try:
                    WebDriverWait(self.driver, self.timeout).until(
                        EC.element_to_be_clickable((By.XPATH, located))
                    ).click()
                    logging.info(f"{located} - Click Success")
                    return
                except StaleElementReferenceException:
                    if attempt == 2:
                        raise
                    time.sleep(0.5)
        except Exception as e:
            raise Exception(f"located = {located}，{e}")

    def Send_keys(self, located: str, keys: str):
        """輸入文字"""
        try:
            WebDriverWait(self.driver, self.timeout).until(
                EC.element_to_be_clickable((By.XPATH, located))
            ).send_keys(keys)
            logging.info(f"{located} - Send_keys Success")
            logging.warning(f"keys = {keys}")
        except Exception as e:
            raise Exception(f"located = {located}，{e}")

    def Click_presence(self, located: str):
        """點擊，元素存在於 DOM 中(不一定可見)"""
        try:
            WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((By.XPATH, located))
            ).click()
            logging.info(f"{located} - Click Success")
        except Exception as e:
            raise Exception(f"located = {located}，{e}")

    def Send_keys_presence(self, located: str, keys: str):
        """輸入文字，元素存在於 DOM 中(不一定可見)"""
        try:
            WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((By.XPATH, located))
            ).send_keys(keys)
            logging.info(f"{located} - Send_keys Success")
            logging.warning(f"keys = {keys}")
        except Exception as e:
            raise Exception(f"located = {located}，{e}")

    def Text(self, located: str) -> str:
        """讀取文字"""
        try:
            value = (
                WebDriverWait(self.driver, self.timeout)
                .until(EC.visibility_of_element_located((By.XPATH, located)))
                .text
            )
            logging.info(f"{located} - Text Success")
            logging.warning(f"text = {value}")
            return value
        except Exception as e:
            raise Exception(f"located = {located}，{e}")

    def Delete(self, located: str):
        """刪除文字"""
        try:
            WebDriverWait(self.driver, self.timeout).until(
                EC.element_to_be_clickable((By.XPATH, located))
            ).send_keys(Keys.CONTROL + "a" + Keys.DELETE)
            logging.info(f"{located} - Delete Success")
        except Exception as e:
            raise Exception(f"located = {located}，{e}")

    def Execute_script(self, script: str) -> str:
        """透過 driver，讓 browser 執行 JS 指令"""
        try:
            value = self.driver.execute_script(script)
            logging.warning(
                f"script = {script}，value = {value} - Execute_script Success"
            )
            return value
        except Exception as e:
            raise Exception(f"script = {script}，{e}")

    def Is_displayed(self, located: str, timeout: Union[None, int] = None) -> bool:
        """判斷元素是否顯示"""
        if timeout is None:
            timeout = self.timeout
        try:
            display = (
                WebDriverWait(self.driver, timeout)
                .until(EC.visibility_of_element_located((By.XPATH, located)))
                .is_displayed()
            )
            logging.warning(f"{located} - Is_displayed ? {display}")
            return display
        except Exception as e:
            raise Exception(f"located = {located}，{e}")

    def Is_enabled(self, located: str, timeout: Union[None, int] = None) -> bool:
        """判斷元素是否可用"""
        if timeout is None:
            timeout = self.timeout
        try:
            enabled = (
                WebDriverWait(self.driver, self.timeout)
                .until(EC.visibility_of_element_located((By.XPATH, located)))
                .is_enabled()
            )
            logging.warning(f"{located} - Is_enabled ? {enabled}")
            return enabled
        except Exception as e:
            raise Exception(f"located = {located}，{e}")

    def Is_selected(self, located: str, timeout: Union[None, int] = None) -> bool:
        """判斷元素是否被選取"""
        if timeout is None:
            timeout = self.timeout
        try:
            selected = (
                WebDriverWait(self.driver, self.timeout)
                .until(EC.visibility_of_element_located((By.XPATH, located)))
                .is_selected()
            )
            logging.warning(f"{located} - Is_selected ? {selected}")
            return selected
        except Exception as e:
            raise Exception(f"located = {located}，{e}")

    def Is_invisible(self, located: str, timeout: Union[None, int] = None) -> bool:
        """等待元素消失 (不再顯示或從 DOM 移除)"""
        if timeout is None:
            timeout = self.timeout
        try:
            invisible = bool(
                WebDriverWait(self.driver, self.timeout).until_not(
                    EC.visibility_of_element_located((By.XPATH, located))
                )
            )
            logging.warning(f"{located} - Is_invisible ? {invisible}")
            return invisible
        except Exception as e:
            raise Exception(f"located = {located}，{e}")

    def actions_move_to_element(self, located: str):
        """將鼠標移到按鈕上 (hover)"""
        actions = ActionChains(self.driver)
        actions.move_to_element(
            WebDriverWait(self.driver, self.timeout).until(
                EC.visibility_of_element_located((By.XPATH, located))
            )
        )
        actions.perform()

    def actions_click(self, located: str):
        """將鼠標移到按鈕上 (hover)"""
        actions = ActionChains(self.driver)
        actions.move_to_element(
            WebDriverWait(self.driver, self.timeout).until(
                EC.element_to_be_clickable((By.XPATH, located))
            )
        )
        actions.click()
        actions.perform()

    def switch_to_alert_accept(self):
        """接受 alert"""
        WebDriverWait(self.driver, self.timeout).until(EC.alert_is_present())
        self.driver.switch_to.alert.accept()
        logging.info("switch_to_alert Success")

    def switch_to_alert_dismiss(self):
        """拒絕 alert"""
        WebDriverWait(self.driver, self.timeout).until(EC.alert_is_present())
        self.driver.switch_to.alert.dismiss()
        logging.info("switch_to_alert Success")

    def Get_alert_text(self) -> str:
        """獲取 alert 文字"""
        WebDriverWait(self.driver, self.timeout).until(EC.alert_is_present())
        text = self.driver.switch_to.alert.text
        logging.info("Get_alert_text Success")
        logging.warning(f"text = {text}")
        return text
