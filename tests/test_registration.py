import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from conftest import REGISTER_URL, LOGIN_URL, VALID_USER


# ── Helper: Fill Registration Form ─────────────────────────────────────────────
def fill_registration_form(driver, data):
    driver.find_element(By.ID, "firstName").clear()
    driver.find_element(By.ID, "firstName").send_keys(data.get("firstName", ""))

    driver.find_element(By.ID, "lastName").clear()
    driver.find_element(By.ID, "lastName").send_keys(data.get("lastName", ""))

    gender_val = data.get("gender", "")
    if gender_val:
        Select(driver.find_element(By.ID, "gender")).select_by_value(gender_val)

    dob = data.get("dateOfBirth", "")
    if dob:
        driver.execute_script(
            "document.getElementById('dateOfBirth').value = arguments[0];", dob
        )

    driver.find_element(By.ID, "email").clear()
    driver.find_element(By.ID, "email").send_keys(data.get("email", ""))

    driver.find_element(By.ID, "username").clear()
    driver.find_element(By.ID, "username").send_keys(data.get("username", ""))

    driver.find_element(By.ID, "password").clear()
    driver.find_element(By.ID, "password").send_keys(data.get("password", ""))

    driver.find_element(By.ID, "confirmPassword").clear()
    driver.find_element(By.ID, "confirmPassword").send_keys(
        data.get("confirmPassword", "")
    )


# ── Helper: Get Message (for error messages — fast response) ───────────────────
def get_error_message(driver, timeout=10):
    """
    Waits for an error message to appear.
    Error messages appear instantly without redirect.
    """
    wait = WebDriverWait(driver, timeout)
    wait.until(EC.visibility_of_element_located((By.ID, "message")))
    return driver.find_element(By.ID, "message").text.strip()


# ── Helper: Get Success Message (polls fast before redirect) ───────────────────
def get_success_message(driver, timeout=10):
    """
    Polls the message div rapidly right after clicking submit.
    Success message appears briefly before the page redirects.
    Uses JavaScript to catch it even if it disappears quickly.
    """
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
            # If page has already redirected check new page
            if "login.html" in driver.current_url:
                # Page redirected — registration was successful
                return last_text if last_text else "redirected_to_login"
        except Exception:
            pass
        time.sleep(0.1)
    return last_text


# ══════════════════════════════════════════════════════════════════════════════
# TEST CASES
# ══════════════════════════════════════════════════════════════════════════════

class TestRegistration:

    # ── reg_001 ────────────────────────────────────────────────────────────────
    def test_reg_001_successful_registration(self, driver):
        """
        reg_001: Successful registration with all valid fields.
        Verifies success message OR redirect to login page.
        """
        driver.get(REGISTER_URL)
        ts   = str(int(time.time()))
        data = {
            **VALID_USER,
            "email":    f"jane_{ts}@test.com",
            "username": f"jane_{ts}",
        }
        fill_registration_form(driver, data)
        driver.find_element(By.ID, "registerBtn").click()

        msg = get_success_message(driver)

        # Success if we got a success message OR were redirected to login
        success = (
            "Welcome to Perla" in msg
            or "created" in msg.lower()
            or "redirected_to_login" in msg
            or "login.html" in driver.current_url
        )
        assert success, \
            f"reg_001 FAILED — msg='{msg}' url='{driver.current_url}'"

    # ── reg_002 ────────────────────────────────────────────────────────────────
    def test_reg_002_empty_first_name(self, driver):
        """
        reg_002: Registration fails when First Name is left empty.
        """
        driver.get(REGISTER_URL)
        data = {**VALID_USER, "firstName": ""}
        fill_registration_form(driver, data)
        driver.find_element(By.ID, "registerBtn").click()

        msg = get_error_message(driver)
        assert "fill in all fields" in msg.lower(), \
            f"reg_002 FAILED — got: '{msg}'"

    # ── reg_003 ────────────────────────────────────────────────────────────────
    def test_reg_003_password_mismatch(self, driver):
        """
        reg_003: Registration fails when passwords do not match.
        """
        driver.get(REGISTER_URL)
        ts   = str(int(time.time()))
        data = {
            **VALID_USER,
            "email":           f"mismatch_{ts}@test.com",
            "username":        f"mismatch_{ts}",
            "password":        "pass123",
            "confirmPassword": "pass999",
        }
        fill_registration_form(driver, data)
        driver.find_element(By.ID, "registerBtn").click()

        msg = get_error_message(driver)
        assert "do not match" in msg.lower(), \
            f"reg_003 FAILED — got: '{msg}'"

    # ── reg_004 ────────────────────────────────────────────────────────────────
    def test_reg_004_password_too_short(self, driver):
        """
        reg_004: Registration fails when password is fewer than 6 characters.
        """
        driver.get(REGISTER_URL)
        ts   = str(int(time.time()))
        data = {
            **VALID_USER,
            "email":           f"short_{ts}@test.com",
            "username":        f"short_{ts}",
            "password":        "abc",
            "confirmPassword": "abc",
        }
        fill_registration_form(driver, data)
        driver.find_element(By.ID, "registerBtn").click()

        msg = get_error_message(driver)
        assert "at least 6" in msg.lower(), \
            f"reg_004 FAILED — got: '{msg}'"

    # ── reg_005 ────────────────────────────────────────────────────────────────
    def test_reg_005_duplicate_email(self, driver):
        """
        reg_005: Registration fails with an already registered email.
        """
        driver.get(REGISTER_URL)
        ts    = str(int(time.time()))
        email = f"dup_{ts}@test.com"
        data  = {
            **VALID_USER,
            "email":    email,
            "username": f"dup_{ts}",
        }

        # First registration — should succeed
        fill_registration_form(driver, data)
        driver.find_element(By.ID, "registerBtn").click()
        time.sleep(3)

        # Second registration with same email — should fail
        driver.get(REGISTER_URL)
        data2 = {**data, "username": f"dup2_{ts}"}
        fill_registration_form(driver, data2)
        driver.find_element(By.ID, "registerBtn").click()

        msg = get_error_message(driver)
        assert "already registered" in msg.lower(), \
            f"reg_005 FAILED — got: '{msg}'"

    # ── reg_006 ────────────────────────────────────────────────────────────────
    def test_reg_006_duplicate_username(self, driver):
        """
        reg_006: Registration fails with an already taken username.
        """
        driver.get(REGISTER_URL)
        ts       = str(int(time.time()))
        username = f"dupuser_{ts}"
        data     = {
            **VALID_USER,
            "email":    f"dupuser_{ts}@test.com",
            "username": username,
        }

        # First registration
        fill_registration_form(driver, data)
        driver.find_element(By.ID, "registerBtn").click()
        time.sleep(3)

        # Second registration with same username
        driver.get(REGISTER_URL)
        data2 = {**data, "email": f"dupuser2_{ts}@test.com"}
        fill_registration_form(driver, data2)
        driver.find_element(By.ID, "registerBtn").click()

        msg = get_error_message(driver)
        assert "already taken" in msg.lower(), \
            f"reg_006 FAILED — got: '{msg}'"

    # ── reg_007 ────────────────────────────────────────────────────────────────
    def test_reg_007_no_gender_selected(self, driver):
        """
        reg_007: Registration fails when Gender is not selected.
        """
        driver.get(REGISTER_URL)
        ts   = str(int(time.time()))
        data = {
            **VALID_USER,
            "email":    f"nogender_{ts}@test.com",
            "username": f"nogender_{ts}",
            "gender":   "",
        }
        fill_registration_form(driver, data)
        driver.find_element(By.ID, "registerBtn").click()

        msg = get_error_message(driver)
        assert "fill in all fields" in msg.lower(), \
            f"reg_007 FAILED — got: '{msg}'"

    # ── reg_008 ────────────────────────────────────────────────────────────────
    def test_reg_008_no_date_of_birth(self, driver):
        """
        reg_008: Registration fails when Date of Birth is not provided.
        """
        driver.get(REGISTER_URL)
        ts   = str(int(time.time()))
        data = {
            **VALID_USER,
            "email":       f"nodob_{ts}@test.com",
            "username":    f"nodob_{ts}",
            "dateOfBirth": "",
        }
        fill_registration_form(driver, data)
        driver.find_element(By.ID, "registerBtn").click()

        msg = get_error_message(driver)
        assert "fill in all fields" in msg.lower(), \
            f"reg_008 FAILED — got: '{msg}'"

    # ── reg_009 — INTENTIONAL FAIL ─────────────────────────────────────────────
    def test_reg_009_intentional_fail_wrong_message(self, driver):
        """
        reg_009: INTENTIONAL FAIL — checks for wrong success message text.
        Designed to FAIL and trigger a screenshot in screenshots/
        """
        driver.get(REGISTER_URL)
        ts   = str(int(time.time()))
        data = {
            **VALID_USER,
            "email":    f"intentional_{ts}@test.com",
            "username": f"intentional_{ts}",
        }
        fill_registration_form(driver, data)
        driver.find_element(By.ID, "registerBtn").click()

        # Wait for redirect to login
        time.sleep(5)

        # ⚠️ WRONG assertion — page redirected to login.html not dashboard.html
        # This is DESIGNED to fail and capture a screenshot
        assert "dashboard.html" in driver.current_url, \
            f"reg_009 INTENTIONAL FAIL — actual URL: '{driver.current_url}'"

    # ── reg_010 ────────────────────────────────────────────────────────────────
    def test_reg_010_button_loading_state(self, driver):
        """
        reg_010: Register button shows loading state during submission.
        """
        driver.get(REGISTER_URL)
        ts   = str(int(time.time()))
        data = {
            **VALID_USER,
            "email":    f"loading_{ts}@test.com",
            "username": f"loading_{ts}",
        }
        fill_registration_form(driver, data)

        btn = driver.find_element(By.ID, "registerBtn")
        btn.click()

        # Poll rapidly for loading state
        loading_detected = False
        for _ in range(20):
            try:
                text     = btn.text
                disabled = not btn.is_enabled()
                if "Creating" in text or "Redirecting" in text or disabled:
                    loading_detected = True
                    break
            except Exception:
                break
            time.sleep(0.1)

        assert loading_detected, \
            "reg_010 FAILED — button did not show loading state"