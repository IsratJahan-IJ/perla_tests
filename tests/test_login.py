import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import REGISTER_URL, LOGIN_URL, PROFILE_URL, VALID_USER


# ── Helper: Fill and Submit Login Form ─────────────────────────────────────────
def do_login(driver, identifier, password):
    driver.get(LOGIN_URL)
    driver.find_element(By.ID, "identifier").clear()
    driver.find_element(By.ID, "identifier").send_keys(identifier)
    driver.find_element(By.ID, "password").clear()
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "loginBtn").click()


# ── Helper: Get Error Message ──────────────────────────────────────────────────
def get_error_message(driver, timeout=10):
    wait = WebDriverWait(driver, timeout)
    wait.until(EC.visibility_of_element_located((By.ID, "message")))
    return driver.find_element(By.ID, "message").text.strip()


# ── Helper: Get Success Message (before redirect) ──────────────────────────────
def get_success_message(driver, timeout=10):
    end_time = time.time() + timeout
    last_text = ""
    while time.time() < end_time:
        try:
            text = driver.execute_script(
                "var el = document.getElementById('message');"
                "return el ? el.innerText.trim() : '';"
            )
            if text:
                last_text = text
            if "profile.html" in driver.current_url:
                return last_text if last_text else "redirected_to_profile"
        except Exception:
            pass
        time.sleep(0.1)
    return last_text


# ── Helper: Register a Fresh Test User ────────────────────────────────────────
def register_test_user(driver, email, username, password="pass123"):
    """Registers a user via the UI so login tests have a valid account."""
    from selenium.webdriver.support.ui import Select
    driver.get(REGISTER_URL)

    driver.find_element(By.ID, "firstName").send_keys("Test")
    driver.find_element(By.ID, "lastName").send_keys("User")
    Select(driver.find_element(By.ID, "gender")).select_by_value("female")
    driver.execute_script(
        "document.getElementById('dateOfBirth').value = '2000-01-01';"
    )
    driver.find_element(By.ID, "email").send_keys(email)
    driver.find_element(By.ID, "username").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "confirmPassword").send_keys(password)
    driver.find_element(By.ID, "registerBtn").click()

    # Poll until page leaves register.html (redirects to login.html)
    end_time = time.time() + 20
    while time.time() < end_time:
        current = driver.current_url
        if "register.html" not in current:
            break
        time.sleep(0.3)

    # Give login page a moment to fully load
    time.sleep(1)


# ══════════════════════════════════════════════════════════════════════════════
# TEST CASES
# ══════════════════════════════════════════════════════════════════════════════

class TestLogin:

    # ── login_001 ──────────────────────────────────────────────────────────────
    def test_login_001_successful_login_with_email(self, driver):
        """
        login_001: Successful login using email address.
        Registers a fresh user first then logs in.
        """
        ts       = str(int(time.time()))
        email    = f"login001_{ts}@test.com"
        username = f"login001_{ts}"

        # Register fresh user
        register_test_user(driver, email, username)

        # Now login with email
        do_login(driver, email, "pass123")

        msg = get_success_message(driver)

        success = (
            "successful" in msg.lower()
            or "redirected_to_profile" in msg
            or "profile.html" in driver.current_url
        )
        assert success, \
            f"login_001 FAILED — msg='{msg}' url='{driver.current_url}'"

    # ── login_002 ──────────────────────────────────────────────────────────────
    def test_login_002_successful_login_with_username(self, driver):
        """
        login_002: Successful login using username.
        """
        ts       = str(int(time.time()))
        email    = f"login002_{ts}@test.com"
        username = f"login002_{ts}"

        register_test_user(driver, email, username)

        # Login with username instead of email
        do_login(driver, username, "pass123")

        msg = get_success_message(driver)

        success = (
            "successful" in msg.lower()
            or "redirected_to_profile" in msg
            or "profile.html" in driver.current_url
        )
        assert success, \
            f"login_002 FAILED — msg='{msg}' url='{driver.current_url}'"

    # ── login_003 ──────────────────────────────────────────────────────────────
    def test_login_003_wrong_password(self, driver):
        """
        login_003: Login fails with correct email but wrong password.
        """
        ts       = str(int(time.time()))
        email    = f"login003_{ts}@test.com"
        username = f"login003_{ts}"

        register_test_user(driver, email, username)

        do_login(driver, email, "wrongpassword")

        msg = get_error_message(driver)
        assert "invalid" in msg.lower(), \
            f"login_003 FAILED — got: '{msg}'"

    # ── login_004 ──────────────────────────────────────────────────────────────
    def test_login_004_nonexistent_email(self, driver):
        """
        login_004: Login fails with a non-existent email address.
        """
        do_login(driver, "nobody_xyz@test.com", "pass123")

        msg = get_error_message(driver)
        assert "invalid" in msg.lower(), \
            f"login_004 FAILED — got: '{msg}'"

    # ── login_005 ──────────────────────────────────────────────────────────────
    def test_login_005_empty_identifier(self, driver):
        """
        login_005: Login fails when Identifier field is empty.
        """
        do_login(driver, "", "pass123")

        msg = get_error_message(driver)
        assert "fill in all fields" in msg.lower(), \
            f"login_005 FAILED — got: '{msg}'"

    # ── login_006 ──────────────────────────────────────────────────────────────
    def test_login_006_empty_password(self, driver):
        """
        login_006: Login fails when Password field is empty.
        """
        do_login(driver, "someone@test.com", "")

        msg = get_error_message(driver)
        assert "fill in all fields" in msg.lower(), \
            f"login_006 FAILED — got: '{msg}'"

    # ── login_007 ──────────────────────────────────────────────────────────────
    def test_login_007_completely_empty_form(self, driver):
        """
        login_007: Login fails when both fields are empty.
        """
        do_login(driver, "", "")

        msg = get_error_message(driver)
        assert "fill in all fields" in msg.lower(), \
            f"login_007 FAILED — got: '{msg}'"

    # ── login_008 — INTENTIONAL FAIL ───────────────────────────────────────────
    def test_login_008_intentional_fail_wrong_redirect(self, driver):
        """
        login_008: INTENTIONAL FAIL — checks for wrong redirect URL.
        Designed to FAIL and trigger a screenshot in screenshots/
        """
        ts       = str(int(time.time()))
        email    = f"login008_{ts}@test.com"
        username = f"login008_{ts}"

        register_test_user(driver, email, username)

        do_login(driver, email, "pass123")

        # Wait for redirect
        time.sleep(5)

        # ⚠️ WRONG expected URL — actual redirect goes to profile.html
        # This is DESIGNED to fail and capture a screenshot
        assert "dashboard.html" in driver.current_url, \
            f"login_008 INTENTIONAL FAIL — actual URL: '{driver.current_url}'"

    # ── login_009 ──────────────────────────────────────────────────────────────
    def test_login_009_unauthenticated_redirect(self, driver):
        """
        login_009: Visiting profile.html without a token redirects to login.
        """
        # Clear any existing token
        driver.get(LOGIN_URL)
        driver.execute_script("localStorage.clear();")

        # Try to visit profile directly
        driver.get(PROFILE_URL)

        # Should be redirected back to login
        WebDriverWait(driver, 10).until(
            EC.url_contains("login.html")
        )
        assert "login.html" in driver.current_url, \
            f"login_009 FAILED — stayed on: '{driver.current_url}'"

    # ── login_010 ──────────────────────────────────────────────────────────────
    def test_login_010_button_loading_state(self, driver):
        """
        login_010: Login button shows loading state during authentication.
        """
        ts       = str(int(time.time()))
        email    = f"login010_{ts}@test.com"
        username = f"login010_{ts}"

        register_test_user(driver, email, username)

        driver.get(LOGIN_URL)
        driver.find_element(By.ID, "identifier").send_keys(email)
        driver.find_element(By.ID, "password").send_keys("pass123")

        btn = driver.find_element(By.ID, "loginBtn")
        btn.click()

        # Poll rapidly for loading state
        loading_detected = False
        for _ in range(20):
            try:
                text     = btn.text
                disabled = not btn.is_enabled()
                if "Signing" in text or disabled:
                    loading_detected = True
                    break
            except Exception:
                break
            time.sleep(0.1)

        assert loading_detected, \
            "login_010 FAILED — button did not show loading state"