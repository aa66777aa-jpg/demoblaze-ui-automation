import logging
import os
import platform
from collections.abc import Generator
from pathlib import Path

import allure
import pytest
import selenium
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.webdriver import WebDriver

from .pages.base_page import Web, WebActionError
from .pages.home_page import HomePage
from .pages.product_page import ProductPage
from .utils.api_client import check_status_code
from .utils.data_loader import load_config

logger = logging.getLogger(__name__)


class SiteUnreachableError(Exception):
    """目標測試網站無法連線或回應非預期 HTTP 狀態碼。"""


@pytest.fixture(scope="session", autouse=True)
def verify_site_reachable() -> None:
    """在啟動瀏覽器前先確認目標網站可正常連線，避免網路中斷時浪費瀏覽器啟動時間。"""
    target_url: str = load_config()["demoblaze"]
    status = check_status_code(target_url)
    if status != 200:
        raise SiteUnreachableError(
            f"目標網站無法連線：{target_url} (HTTP status={status})"
        )


def pytest_addoption(parser: pytest.Parser) -> None:
    """新增 --headed 指令列參數，方便本機除錯時顯示瀏覽器而不必改動 config.yaml。"""
    parser.addoption(
        "--headed",
        action="store_true",
        default=False,
        help="強制以視窗模式（非 headless）啟動 Chrome 瀏覽器",
    )


def _resolve_headless(pytest_config: pytest.Config) -> bool:
    """依優先順序決定是否啟用 headless：--headed 旗標 > HEADLESS 環境變數 > config.yaml。"""
    if pytest_config.getoption("--headed"):
        return False

    env_val = os.getenv("HEADLESS")
    if env_val is not None:
        return env_val.strip().lower() not in {"0", "false", "no"}

    return bool(load_config()["headless"])


def _build_chrome_driver(*, headless: bool) -> WebDriver:
    """建立並設定 Chrome WebDriver。"""
    options = ChromeOptions()
    prefs = {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    }
    options.add_experimental_option("prefs", prefs)
    options.add_argument("--start-maximized")

    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

    return webdriver.Chrome(options=options)


@pytest.fixture()
def chrome_driver(request: pytest.FixtureRequest) -> Generator[WebDriver, None, None]:
    """提供 Chrome WebDriver，測試結束後自動關閉瀏覽器。"""
    headless = _resolve_headless(request.config)
    driver = _build_chrome_driver(headless=headless)
    try:
        yield driver
    finally:
        driver.quit()


@pytest.fixture()
def product_in_cart(chrome_driver: WebDriver) -> WebDriver:
    """共用前置：確認首頁開啟、切換至 Laptops、選取指定商品並加入購物車。"""
    config = load_config()
    product_name: str = config["purchase"]["product"]

    HomePage(chrome_driver).navigate().go_to_laptops()
    ProductPage(chrome_driver).select(product_name).add_to_cart()

    return chrome_driver


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item, call: pytest.CallInfo[None]
) -> Generator[None, pytest.TestReport, None]:
    """測試失敗或預期失敗（xfail）時，自動擷取當前畫面與網址附加至 Allure 報告。"""
    outcome = yield
    report = outcome.get_result()

    is_unexpected_failure = report.when in ("setup", "call") and report.failed
    is_expected_bug_xfail = report.when == "call" and hasattr(report, "wasxfail")
    if not (is_unexpected_failure or is_expected_bug_xfail):
        return

    driver: WebDriver | None = item.funcargs.get("chrome_driver")  # type: ignore[attr-defined]
    if driver is None:
        return

    tag = "xfail_evidence" if is_expected_bug_xfail else f"failure_{report.when}"
    try:
        Web(driver).screenshot(tag)
        allure.attach(
            driver.current_url,
            name="Current URL",
            attachment_type=allure.attachment_type.URI_LIST,
        )
    except WebActionError as e:
        logger.warning(f"自動截圖失敗：{e}")


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """測試結束時寫入 Allure environment.properties，讓報告首頁呈現測試環境資訊。"""
    del exitstatus
    allure_dir = session.config.getoption("--alluredir")
    if not allure_dir:
        return

    results_path = Path(str(allure_dir))
    results_path.mkdir(parents=True, exist_ok=True)

    config = load_config()
    headless = _resolve_headless(session.config)
    env_lines = [
        f"Target_URL={config['demoblaze']}",
        "Browser=Google Chrome",
        f"Headless={headless}",
        f"OS={platform.system()} {platform.release()}",
        f"Python={platform.python_version()}",
        f"Selenium={selenium.__version__}",
        f"Pytest={pytest.__version__}",
    ]
    (results_path / "environment.properties").write_text(
        "\n".join(env_lines) + "\n",
        encoding="utf-8",
    )
