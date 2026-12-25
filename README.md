# Perla Tests — Selenium Automation

Automated browser tests for **[Perla](https://github.com/IsratJahan-IJ/perla)**, a personal task and wish manager. The suite is written in Python with Selenium WebDriver and Pytest, and it checks registration, login and the profile page the way a real user would, by driving Chrome.

---

## What Is Tested

| Module       | File                         | Tests | Covers                                                                                                             |
| ------------ | ---------------------------- | ----- | ------------------------------------------------------------------------------------------------------------------ |
| Registration | `tests/test_registration.py` | 10    | valid sign-up, empty fields, password mismatch, short password, duplicate email, duplicate username, loading state |
| Login        | `tests/test_login.py`        | 10    | login by email and by username, wrong password, unknown user, empty fields, redirect protection, loading state     |
| Profile      | `tests/test_profile.py`      | 8     | page load, dashboard stats, add and cancel bio, username display, navbar, logout, navigation                       |

**Total: 28 tests.** Test IDs follow the pattern `reg_001`, `login_001`, `prof_001`.

### Two Intentional Failures

`reg_009` and `login_008` are **designed to fail**. They assert wrong values on purpose, so each run proves that failure screenshots and the bug report are generated correctly. A healthy run shows **26 passed and 2 failed**.

---

## Requirements

- Python 3 (developed on Python 3.13)
- Google Chrome
- An internet connection on the first run, so `webdriver-manager` can download a matching ChromeDriver
- The Perla app running locally (see the next section)

---

## Before You Run the Tests

The tests open the real app in a browser, so Perla must be running first.

1. Clone and set up Perla from [its repository](https://github.com/IsratJahan-IJ/perla).
2. Start the backend from the `perla` folder:
   ```bash
   npm run dev
   ```
   It should print `Perla server is running on http://localhost:3000`.
3. Open the `perla` folder in VS Code, right-click `frontend/pages/register.html` and choose **Open with Live Server**. The site must be reachable at `http://127.0.0.1:5500/frontend/pages/`.

If your frontend runs on a different address, change `BASE_URL` at the top of `conftest.py`.

---

## Setup

```bash
git clone https://github.com/IsratJahan-IJ/perla_tests.git
cd perla_tests
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows (PowerShell)
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

Install the packages:

```bash
pip install -r requirements.txt
```

---

## Running the Tests

Run the whole suite with one command:

```bash
python run_all.py
```

Run a single module:

```bash
pytest tests/test_registration.py -v
pytest tests/test_login.py -v
pytest tests/test_profile.py -v
```

A full run takes several minutes because every test opens its own browser and most of them register a new user first.

To run without a visible browser window, open `conftest.py` and remove the `#` from this line:

```python
# options.add_argument("--headless=new")
```

---

## Output

Each run produces three things:

| Output           | What it contains                                                                                |
| ---------------- | ----------------------------------------------------------------------------------------------- |
| `report.html`    | A self-contained HTML report with the result of every test                                      |
| `bug_report.txt` | One entry per failed test, with timestamp, error text and screenshot path, plus a final summary |
| `screenshots/`   | A PNG saved automatically at the moment a test fails                                            |

---

## Project Structure

```
perla_tests/
├── tests/
│   ├── test_registration.py
│   ├── test_login.py
│   └── test_profile.py
├── conftest.py        # browser setup, URLs, screenshot and bug-report hooks
├── run_all.py         # runs the full suite and builds the report
├── requirements.txt   # selenium, pytest, webdriver-manager, pytest-html
├── report.html
├── bug_report.txt
└── screenshots/
```

---

## Good to Know

- Every test that needs a user registers a new one with a timestamp in the email and username, so runs never clash. Each run therefore **adds test accounts to Perla's database**.
- The success messages in Perla disappear within seconds, so the tests poll the page quickly with JavaScript instead of waiting for fixed times.

---

## Author

Israt Jahan — [@IsratJahan-IJ](https://github.com/IsratJahan-IJ)
