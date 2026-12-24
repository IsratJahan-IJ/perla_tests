import pytest
import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "screenshots")
BUG_REPORT_PATH = os.path.join(BASE_DIR, "bug_report.txt")

# ── URLs ───────────────────────────────────────────────────────────────────────
BASE_URL     = "http://127.0.0.1:5500/frontend/pages"
REGISTER_URL = f"{BASE_URL}/register.html"
LOGIN_URL    = f"{BASE_URL}/login.html"
PROFILE_URL  = f"{BASE_URL}/profile.html"
WISHLIST_URL = f"{BASE_URL}/wishlist.html"
TASKLIST_URL = f"{BASE_URL}/tasklist.html"
SETTINGS_URL = f"{BASE_URL}/settings.html"

# ── Test Data ──────────────────────────────────────────────────────────────────
VALID_USER = {
    "firstName":       "Jane",
    "lastName":        "Doe",
    "gender":          "female",
    "dateOfBirth":     "2000-05-10",
    "email":           "jane_auto@test.com",
    "username":        "jane_auto",
    "password":        "pass123",
    "confirmPassword": "pass123",
}

# ── Ensure screenshots folder exists ───────────────────────────────────────────
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)


# ── WebDriver Fixture ──────────────────────────────────────────────────────────
@pytest.fixture(scope="function")
def driver():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-popup-blocking")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])

    # Uncomment to run headless (no browser window):
    # options.add_argument("--headless=new")

    service = Service(ChromeDriverManager().install())
    chrome  = webdriver.Chrome(service=service, options=options)
    chrome.implicitly_wait(8)

    yield chrome

    chrome.quit()


# ── Screenshot + Bug Report on Failure ─────────────────────────────────────────
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report  = outcome.get_result()

    if report.when == "call" and report.failed:
        driver = item.funcargs.get("driver")

        if driver:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            test_name = item.name
            filename  = f"{test_name}_{timestamp}.png"
            filepath  = os.path.join(SCREENSHOTS_DIR, filename)

            try:
                driver.save_screenshot(filepath)
                screenshot_status = f"Screenshot saved → {filepath}"
            except Exception as e:
                screenshot_status = f"Screenshot FAILED: {e}"

            with open(BUG_REPORT_PATH, "a", encoding="utf-8") as f:
                f.write("=" * 70 + "\n")
                f.write(f"[FAILED TEST]  {test_name}\n")
                f.write(f"[TIMESTAMP]    {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"[FILE]         {item.fspath}\n")
                f.write(f"[SCREENSHOT]   {screenshot_status}\n")
                if report.longreprtext:
                    f.write(f"[ERROR]\n{report.longreprtext[:800]}\n")
                f.write("=" * 70 + "\n\n")


# ── Session Start — Fresh Bug Report ───────────────────────────────────────────
def pytest_sessionstart(session):
    with open(BUG_REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write("  PERLA — AUTOMATED TEST BUG REPORT\n")
        f.write(f"  Generated : {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 70 + "\n\n")


# ── Terminal Summary — replaces pytest_sessionend ──────────────────────────────
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    passed  = len(terminalreporter.stats.get("passed",  []))
    failed  = len(terminalreporter.stats.get("failed",  []))
    errors  = len(terminalreporter.stats.get("error",   []))
    skipped = len(terminalreporter.stats.get("skipped", []))
    total   = passed + failed + errors + skipped

    with open(BUG_REPORT_PATH, "a", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write("  FINAL SUMMARY\n")
        f.write(f"  Total   : {total}\n")
        f.write(f"  Passed  : {passed}\n")
        f.write(f"  Failed  : {failed}\n")
        f.write(f"  Errors  : {errors}\n")
        f.write(f"  Skipped : {skipped}\n")
        f.write(f"  Status  : {exitstatus}\n")
        f.write("=" * 70 + "\n")