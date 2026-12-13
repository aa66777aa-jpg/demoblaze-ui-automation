# AGENTS.md

本文件提供給 AI coding agent（Claude Code、Codex、Cursor、Antigravity 等）在此專案中工作的指引。

## 自動化規則（每次修改後必須主動執行，不用等使用者要求）

- **自動執行 `just lint`**：完成任何程式碼修改後，主動跑一次 `just lint`（`uv run ruff check --fix .` + `uv run ruff format .` + `uv run ruff clean`），確認沒有殘留錯誤；有殘留錯誤就修到乾淨為止，不要留給使用者發現。
- **自動更新 [Readme.md](Readme.md)**：只要變更影響到 Readme.md 裡描述的安裝步驟、指令、專案結構、依賴套件版本或測試案例清單，主動同步更新 Readme.md，不用等使用者提醒。
- **自動更新本文件（AGENTS.md）**：只要變更影響到這裡描述的程式碼慣例、常用指令、專案結構或規則（例如新增 lint 規則、改變例外處理模式、調整 Justfile），主動同步更新本文件，讓內容不落後於實際程式碼。

## 專案概觀

針對 [DemoBlaze](https://www.demoblaze.com/) 網站撰寫的 Selenium UI 自動化測試專案，採用 **Page Object Model (POM)** 架構，包含正向結帳流程（含訂單 `Id` 與 `Amount` 解析驗證）與參數化負向測試，並整合 Allure Report 產生測試報告。詳細背景、測試案例清單、缺陷報告摘要與 CI 說明請見 [Readme.md](Readme.md)。

## 環境與常用指令

- Python 3.10+、Google Chrome、[uv](https://docs.astral.sh/uv/)、[just](https://github.com/casey/just)、Allure Commandline。
- 安裝依賴（含 dev 群組的 `ruff`）：`uv sync`
- 執行所有測試（預設 headless）：`just test`（等同 `uv run python -m pytest`）
- 以視窗模式執行測試（不改設定檔）：`just test-headed`（或 `HEADLESS=false uv run python -m pytest`）
- 執行單一測試檔：`just test tests/cases/test_purchase_flow.py`
- 執行單一測試：`just test tests/cases/test_purchase_flow.py::test_purchase_sony_vaio_i5`
- Lint / 格式化：`just lint`
- Lint 唯讀檢查（CI 使用）：`just lint-check`
- 開啟 Allure 報告：`just report`
- 完整指令清單見 [Justfile](Justfile)。

修改程式碼後，務必先跑 `just lint` 再跑 `just test`，兩者都通過才算完成。

## 專案結構

```text
tests/
├── cases/            # 測試案例（僅放測試邏輯，不放定位器或底層 Selenium 操作）
├── pages/            # Page Object：封裝各頁面操作，方法回傳 self 以支援鏈式呼叫，並標註 @allure.step
│   └── base_page.py  # Web 類別：Selenium 底層封裝（Explicit Wait、點擊、輸入、Alert、截圖…）
├── locators/         # 依頁面拆分的 XPath 定位器與樣板（YAML）
├── utils/            # data_loader / api_client / time_utils
├── conftest.py       # 共用 fixtures（verify_site_reachable、chrome_driver、product_in_cart）與 Allure Hooks
└── config.yaml       # 執行參數（headless、URL、正向測試用購買資料與預期金額）
```

> Pytest 與 Ruff 的所有設定已統一收斂於 [pyproject.toml](pyproject.toml)（不再單獨維護 `pytest.ini`）。

## 程式碼慣例（修改或新增程式碼時請遵循）

- **不要在 `tests/cases/*.py` 或 `tests/pages/*.py` 裡直接寫死 XPath**。UI 操作一律透過 `tests/pages/` 的 Page Object；新增的元素定位器（包含動態參數樣板如 `"//a[normalize-space()='{product_name}']"`）一律放進對應的 `tests/locators/*.yaml`。
- **禁止使用 `time.sleep()` 固定秒數死等**。所有等待與 `StaleElementReferenceException` 重試一律透過 `base_page.py` 的 `WebDriverWait`（如 `ignored_exceptions=(StaleElementReferenceException,)` 或 `EC.staleness_of` 同步 AJAX 刷新）完成。
- Page Object 的操作方法統一使用 PEP 8 `snake_case`、標註 `@allure.step(...)`，並回傳 `self`（見 [home_page.py](tests/pages/home_page.py)）以維持 fluent-interface 風格。
- 所有 Selenium 底層操作都透過 `base_page.py` 的 `Web` 類別（`get`、`click`、`send_keys`、`clear`、`text`、`is_displayed`、`accept_alert`、`get_alert_text`、`screenshot`…）：
  - 使用模組層級的 `logger = logging.getLogger(__name__)` 記錄（直接呼叫 `logging.info(...)` 會被 ruff `LOG015` 擋下）。
  - `try/except` 只捕捉具體的 `selenium.common.exceptions.WebDriverException`（不要捕捉裸 `Exception`，會被 `BLE001` 擋下）。
  - 拋出例外時使用自訂例外並保留上下文：`raise WebActionError(f"located = {located}，{e}") from e`（不要 `raise Exception(...)`，會被 `TRY002` 擋下）。
- 定位器與設定僅讀取一次（`load_config()` / `load_locators()` 皆有 `@functools.cache`），不要在測試迴圈內重複讀檔。
- 測試案例使用 Allure 裝飾器（`@allure.epic` / `@allure.feature` / `@allure.severity` / `@allure.title` / `@allure.description`）描述情境，內文用 Arrange / Act / Assert 註解分段。
- 針對真實存在且尚未修復的目標網站缺陷（如 `BUG-001`），使用 `@pytest.mark.xfail(strict=True, reason=...)` 搭配 `@allure.issue(...)` 標記，讓 CI 能區分「已知缺陷」與「非預期回歸失敗」。
- 註解與 docstring 使用繁體中文，維持單行或精簡段落、說明「為什麼」而非重述程式碼。
- 型別提示（type hints）為必要慣例，公開函式與方法皆需標註參數與回傳型別（考慮 Python 3.10 相容性，Page Object 回傳自身型別時搭配 `from __future__ import annotations`）。

## 設定與資料

- `tests/config.yaml`：`headless` 預設為 `True` 以確保 CI 可執行；本機除錯請優先使用 `just test-headed`、`pytest --headed` 或環境變數 `HEADLESS=false`，避免誤將 `headless: False` 提交至版控。
- `allure-results/`、`allure-report/`、`logs/`、`__pycache__/` 皆已列入 [.gitignore](.gitignore)，切勿簽入版控。

## 測試與報告

- `pyproject.toml` 的 `[tool.pytest.ini_options]` 已設定 `--alluredir=allure-results --clean-alluredir`、live log 輸出到 console 與 `logs/test.log`。
- `conftest.py` 內建 `pytest_runtest_makereport`（失敗與 `xfail` 自動截圖附加至 Allure）與 `pytest_sessionfinish`（自動產生 `allure-results/environment.properties`）。
- CI（`.github/workflows/main.yml`）在 `ubuntu-latest` 上依序執行 `ruff` 檢查與 `pytest`。已知缺陷透過 `xfail(strict=True)` 管理，因此非預期的測試失敗會正確使 Job 亮紅燈；同時報告產生與 GitHub Pages 部署步驟皆設有 `if: always()`（且排除 `cancelled`），保留「即使測試失敗也要產出並部署最新報告」的設計。

## 提交前檢查清單

1. `just lint` 與 `just lint-check` 通過
2. `just test` 通過（正向測試 `PASSED`、已知缺陷負向測試 `XFAIL`）
3. 若新增/調整定位器或設定，確認對應 YAML 檔已更新，程式碼未寫死定位器或 `time.sleep`
4. `Readme.md`、`AGENTS.md` 已依「自動化規則」同步更新
