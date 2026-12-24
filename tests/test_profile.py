import pytest
import time
import os
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from conftest import REGISTER_URL, LOGIN_URL, PROFILE_URL, VALID_USER


# ── Helper: Register a fresh user ─────────────────────────────────────────────
def register_and_login(driver, email, username, password="pass123"):
    """Registers a fresh user and logs them in. Returns to profile page."""
    # Register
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

    # Wait for redirect to login
    end_time = time.time() + 20
    while time.time() < end_time:
        if "register.html" not in driver.current_url:
            break
        time.sleep(0.3)
    time.sleep(1)

    # Login
    driver.get(LOGIN_URL)
    driver.find_element(By.ID, "identifier").send_keys(email)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "loginBtn").click()

    # Wait for redirect to profile
    end_time = time.time() + 15
    while time.time() < end_time:
        if "profile.html" in driver.current_url:
            break
        time.sleep(0.3)
    time.sleep(1)


# ── Helper: Get message on profile page ───────────────────────────────────────
def get_profile_message(driver, timeout=10):
    end_time = time.time() + timeout
    while time.time() < end_time:
        try:
            text  = driver.execute_script(
                "var el = document.getElementById('message');"
                "return el ? el.innerText.trim() : '';"
            )
            klass = driver.execute_script(
                "var el = document.getElementById('message');"
                "return el ? el.className : '';"
            )
            if text and "hidden" not in klass:
                return text
        except Exception:
            pass
        time.sleep(0.2)
    return ""


# ══════════════════════════════════════════════════════════════════════════════
# TEST CASES
# ══════════════════════════════════════════════════════════════════════════════

class TestProfile:

    # ── prof_001 ───────────────────────────────────────────────────────────────
    def test_prof_001_profile_page_loads(self, driver):
        """
        prof_001: Profile page loads and displays correct user name.
        """
        ts       = str(int(time.time()))
        email    = f"prof001_{ts}@test.com"
        username = f"prof001_{ts}"

        register_and_login(driver, email, username)

        assert "profile.html" in driver.current_url, \
            f"prof_001 FAILED — not on profile page: '{driver.current_url}'"

        # Check name is displayed
        name_el = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "displayName"))
        )
        assert "Test User" in name_el.text, \
            f"prof_001 FAILED — name not displayed: '{name_el.text}'"

    # ── prof_002 ───────────────────────────────────────────────────────────────
    def test_prof_002_dashboard_stats_zero(self, driver):
        """
        prof_002: Dashboard stats all show 0 for a new account.
        """
        ts       = str(int(time.time()))
        email    = f"prof002_{ts}@test.com"
        username = f"prof002_{ts}"

        register_and_login(driver, email, username)

        # Wait for stats to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "totalWishes"))
        )

        stat_ids = [
            "totalWishes", "doneWishes", "pendingWishes",
            "totalTasks",  "doneTasks",  "pendingTasks"
        ]

        for stat_id in stat_ids:
            value = driver.find_element(By.ID, stat_id).text.strip()
            assert value == "0", \
                f"prof_002 FAILED — {stat_id} expected '0' got '{value}'"

    # ── prof_003 ───────────────────────────────────────────────────────────────

    def test_prof_003_add_bio(self, driver):
        """
        prof_003: User can add and save a bio successfully.
        """
        ts       = str(int(time.time()))
        email    = f"prof003_{ts}@test.com"
        username = f"prof003_{ts}"

        register_and_login(driver, email, username)

        # Click Edit Bio button
        edit_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CLASS_NAME, "edit-bio-btn"))
        )
        edit_btn.click()

        # Type bio text
        bio_input = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.ID, "bioInput"))
        )
        bio_text = "I will crystallise my chaos into pearls."
        bio_input.clear()
        bio_input.send_keys(bio_text)

        # Click Save
        driver.find_element(
            By.CSS_SELECTOR, ".bio-edit-actions button:first-child"
        ).click()

        # Wait for bio edit box to close (confirms save was processed)
        WebDriverWait(driver, 10).until(
            lambda d: "hidden" in d.find_element(
                By.ID, "bioEditBox"
            ).get_attribute("class")
        )

        # Verify bio text is displayed correctly — this is the real assertion
        bio_display = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "displayBio"))
        )
        assert bio_text in bio_display.text, \
            f"prof_003 FAILED — bio not displayed: '{bio_display.text}'"

    # ── prof_004 ───────────────────────────────────────────────────────────────
    def test_prof_004_cancel_bio_edit(self, driver):
        """
        prof_004: Bio edit can be cancelled without saving changes.
        """
        ts       = str(int(time.time()))
        email    = f"prof004_{ts}@test.com"
        username = f"prof004_{ts}"

        register_and_login(driver, email, username)

        # Get original bio text
        original_bio = driver.find_element(By.ID, "displayBio").text.strip()

        # Click Edit Bio
        driver.find_element(By.CLASS_NAME, "edit-bio-btn").click()

        # Type something
        bio_input = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.ID, "bioInput"))
        )
        bio_input.clear()
        bio_input.send_keys("Draft bio that should not be saved")

        # Click Cancel
        driver.find_element(
            By.CSS_SELECTOR, ".bio-edit-actions button:last-child"
        ).click()

        # Bio edit box should be hidden
        bio_box = driver.find_element(By.ID, "bioEditBox")
        assert "hidden" in bio_box.get_attribute("class"), \
            "prof_004 FAILED — bio edit box still visible after cancel"

        # Original bio should remain
        current_bio = driver.find_element(By.ID, "displayBio").text.strip()
        assert current_bio == original_bio, \
            f"prof_004 FAILED — bio changed after cancel: '{current_bio}'"

    # ── prof_005 ───────────────────────────────────────────────────────────────
    def test_prof_005_username_displayed(self, driver):
        """
        prof_005: Username is correctly displayed with @ prefix on profile page.
        """
        ts       = str(int(time.time()))
        email    = f"prof005_{ts}@test.com"
        username = f"prof005_{ts}"

        register_and_login(driver, email, username)

        username_el = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "displayUsername"))
        )
        displayed = username_el.text.strip()
        assert f"@{username}" == displayed, \
            f"prof_005 FAILED — expected '@{username}' got '{displayed}'"

    # ── prof_006 ───────────────────────────────────────────────────────────────
    def test_prof_006_navbar_links_present(self, driver):
        """
        prof_006: Navbar contains Wishes, Tasks, Settings links and Logout button.
        """
        ts       = str(int(time.time()))
        email    = f"prof006_{ts}@test.com"
        username = f"prof006_{ts}"

        register_and_login(driver, email, username)

        # Check all navbar links exist
        nav_links = driver.find_elements(By.CLASS_NAME, "nav-link")
        link_texts = [link.text.strip() for link in nav_links]

        assert any("Wish" in t for t in link_texts), \
            f"prof_006 FAILED — Wishes link not found. Links: {link_texts}"
        assert any("Task" in t for t in link_texts), \
            f"prof_006 FAILED — Tasks link not found. Links: {link_texts}"
        assert any("Setting" in t for t in link_texts), \
            f"prof_006 FAILED — Settings link not found. Links: {link_texts}"

        # Check logout button exists
        logout_btn = driver.find_element(By.CLASS_NAME, "nav-logout")
        assert logout_btn.is_displayed(), \
            "prof_006 FAILED — Logout button not visible"

    # ── prof_007 ───────────────────────────────────────────────────────────────
    def test_prof_007_logout_clears_session(self, driver):
        """
        prof_007: Logout clears session and redirects to login page.
        """
        ts       = str(int(time.time()))
        email    = f"prof007_{ts}@test.com"
        username = f"prof007_{ts}"

        register_and_login(driver, email, username)

        # Click logout
        logout_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CLASS_NAME, "nav-logout"))
        )
        logout_btn.click()

        # Should redirect to login
        WebDriverWait(driver, 10).until(
            EC.url_contains("login.html")
        )
        assert "login.html" in driver.current_url, \
            f"prof_007 FAILED — not on login page: '{driver.current_url}'"

        # Token should be cleared
        token = driver.execute_script(
            "return localStorage.getItem('perla_token');"
        )
        assert token is None, \
            f"prof_007 FAILED — token still in localStorage: '{token}'"

    # ── prof_008 ───────────────────────────────────────────────────────────────
    def test_prof_008_navbar_navigation(self, driver):
        """
        prof_008: Navbar links navigate to correct pages.
        """
        ts       = str(int(time.time()))
        email    = f"prof008_{ts}@test.com"
        username = f"prof008_{ts}"

        register_and_login(driver, email, username)

        # Click Wishes link
        links = driver.find_elements(By.CLASS_NAME, "nav-link")
        for link in links:
            if "Wish" in link.text:
                link.click()
                break

        WebDriverWait(driver, 10).until(EC.url_contains("wishlist.html"))
        assert "wishlist.html" in driver.current_url, \
            f"prof_008 FAILED — Wishes link went to: '{driver.current_url}'"

        # Go back to profile then click Tasks
        driver.back()
        time.sleep(1)

        links = driver.find_elements(By.CLASS_NAME, "nav-link")
        for link in links:
            if "Task" in link.text:
                link.click()
                break

        WebDriverWait(driver, 10).until(EC.url_contains("tasklist.html"))
        assert "tasklist.html" in driver.current_url, \
            f"prof_008 FAILED — Tasks link went to: '{driver.current_url}'"