# AGENTS.md

本文件提供給 AI coding agent（Claude Code、Codex、Cursor 等）在此專案中工作的指引。

## 自動化規則（每次修改後必須主動執行，不用等使用者要求）

- **自動執行 `just lint`**：完成任何程式碼修改後，主動跑一次 `just lint`（`ruff check --fix` + `ruff format` + `ruff clean`），確認沒有殘留錯誤；有殘留錯誤就修到乾淨為止，不要留給使用者發現。
- **自動更新 [Readme.md](Readme.md)**：只要變更影響到 Readme.md 裡描述的安裝步驟、指令、專案結構、依賴套件版本或測試案例清單，主動同步更新 Readme.md，不用等使用者提醒。
- **自動更新本文件（AGENTS.md）**：只要變更影響到這裡描述的程式碼慣例、常用指令、專案結構或規則（例如新增 lint 規則、改變例外處理模式、調整 Justfile），主動同步更新本文件，讓內容不落後於實際程式碼。

## 專案概觀

針對 [DemoBlaze](https://www.demoblaze.com/) 網站撰寫的 Selenium UI 自動化測試專案，採用 **Page Object Model (POM)** 架構，包含正向結帳流程與負向測試，並整合 Allure Report 產生測試報告。詳細背景、測試案例清單與 CI 說明請見 [Readme.md](Readme.md)。

## 環境與常用指令

- Python 3.10+、Google Chrome、[uv](https://docs.astral.sh/uv/)、[just](https://github.com/casey/just)、Allure Commandline。
- 安裝依賴：`uv sync`
- 執行所有測試：`just test`（等同 `uv run python -m pytest`）
- 執行單一測試檔：`uv run python -m pytest tests/cases/test_purchase_flow.py`
- 執行單一測試：`uv run python -m pytest tests/cases/test_purchase_flow.py::test_purchase_sony_vaio_i5`
- Lint / 格式化：`just lint`（`ruff check --fix` + `ruff format` + `ruff clean`）
- 開啟 Allure 報告：`just report`
- 完整指令清單見 [Justfile](Justfile)。

修改程式碼後，務必先跑 `just lint` 再跑 `just test`，兩者都通過才算完成。

## 專案結構

```
tests/
├── cases/            # 測試案例（僅放測試邏輯，不放定位器或底層 Selenium 操作）
├── pages/            # Page Object：封裝各頁面操作，方法回傳 self 以支援鏈式呼叫
│   └── base_page.py  # Web 類別：Selenium 底層封裝（等待、點擊、輸入、截圖…）
├── locators/          # 依頁面拆分的 XPath 定位器（YAML）
├── utils/             # data_loader / api_client / time_utils / file_utils
├── conftest.py        # 共用 fixtures（chrome_driver、product_in_cart）
└── config.yaml        # 執行參數（headless、URL、正向測試用購買資料）
```

## 程式碼慣例（修改或新增程式碼時請遵循）

- **不要在 `tests/cases/*.py` 裡直接寫 XPath 或呼叫 Selenium API**。UI 操作一律透過 `tests/pages/` 的 Page Object；新增的元素定位器放進對應的 `tests/locators/*.yaml`，不要寫死在程式碼中。
- Page Object 的方法會回傳 `self`（見 [home_page.py](tests/pages/home_page.py)），維持這個 fluent-interface 風格。
- 所有 Selenium 底層操作都透過 `base_page.py` 的 `Web` 類別（`Click`、`Send_keys`、`Is_displayed`…），已內建等待、重試與 logging；新增底層操作時比照現有方法：`WebDriverWait` + 明確等待條件、用模組層級的 `logger = logging.getLogger(__name__)` 記錄（不要直接呼叫 `logging.info(...)`，會被 ruff `LOG015` 擋下），`try/except` 只捕捉 `selenium.common.exceptions.WebDriverException`（不要捕捉裸的 `Exception`，會被 `BLE001` 擋下），並用 `raise WebActionError(f"located = {located}，{e}") from e` 帶出原始例外與 context（不要 `raise Exception(...)`，會被 `TRY002` 擋下）。其他模組（`cart_page.py`、`api_client.py`、`data_loader.py`、`file_utils.py`）也已改成同樣的 per-module logger + 自訂例外類別模式，新增程式碼請比照辦理。
- 定位器與設定僅在模組載入時讀取一次（`load_config()` / `load_locators()` 皆有 `functools.lru_cache`），不要在測試迴圈內重複讀檔。
- 測試案例使用 Allure 裝飾器（`@allure.epic` / `@allure.feature` / `@allure.title` / `@allure.description`）描述情境，內文用 Arrange / Act / Assert 註解分段（見 [test_purchase_flow.py](tests/cases/test_purchase_flow.py)）。
- 註解與 docstring 使用繁體中文，維持與現有程式碼一致的語氣（單行、說明「為什麼」而非重述程式碼）。
- 型別提示（type hints）為必要慣例，公開方法皆需標註參數與回傳型別。
- 共用的前置步驟（如「加入購物車」）抽成 `conftest.py` 中的 fixture（如 `product_in_cart`），避免在多個測試檔重複。

## 設定與資料

- `tests/config.yaml`：`headless` 控制是否顯示瀏覽器；`purchase` 區塊是正向測試用的購買資料。修改預設行為前先確認是否會影響 CI（CI 需要 headless）。
- 新增/修改元素定位器只需改對應的 `tests/locators/*.yaml`，不需要動測試邏輯。

## 測試與報告

- `pytest.ini` 已設定 `--alluredir allure-results --clean-alluredir`、live log 輸出到 console 與 `logs/test.log`，執行測試前會自動清空 `allure-results/`（該資料夾不納入版控）。
- CI（`.github/workflows/main.yml`）在 `windows-latest` 上執行，測試失敗不會中斷流程（`continue-on-error: true`），會繼續產生並部署 Allure 報告到 GitHub Pages（僅限推送到 `main`）。修改 CI 相關設定時請注意這個「測試失敗也要出報告」的設計。

## 提交前檢查清單

1. `just lint` 通過（見上方「自動化規則」，應已主動執行過）
2. `just test` 通過（或已知失敗原因與現有負向測試預期一致）
3. 若新增/調整定位器或設定，確認對應 YAML 檔已更新，測試程式碼未寫死定位器
4. `Readme.md`、`AGENTS.md` 已依「自動化規則」同步更新
