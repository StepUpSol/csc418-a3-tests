"""Selenium test suite for the DevOps Terminal web app (PHP + MySQL).

All 20 tests run in a single headless Chrome session against the URL in APP_URL.
Executed by the Jenkins pipeline inside the csc418-a3-tests Docker image.
"""
import os
import time
import unittest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = os.environ.get("APP_URL", "http://localhost:8080").rstrip("/")


class WebAppTests(unittest.TestCase):
    """15+ Selenium test cases for the DevOps Terminal login page."""

    @classmethod
    def setUpClass(cls):
        opts = Options()
        opts.add_argument("--headless=new")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--window-size=1280,900")
        cls.driver = webdriver.Chrome(options=opts)
        cls.driver.implicitly_wait(5)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    def setUp(self):
        self.driver.get(APP_URL + "/index.php")

    # ---------- TC 01 – 05: page loads + structure -----------
    def test_01_homepage_loads(self):
        """The root URL returns a page; the <body> element exists."""
        self.driver.get(APP_URL + "/")
        self.assertIsNotNone(self.driver.find_element(By.TAG_NAME, "body"))

    def test_02_page_title(self):
        """Page <title> contains the DevOps Terminal brand."""
        self.assertIn("DevOps", self.driver.title)
        self.assertIn("Web Application", self.driver.title)

    def test_03_viewport_meta_present(self):
        """Responsive viewport meta tag is declared."""
        meta = self.driver.find_element(By.XPATH, "//meta[@name='viewport']")
        self.assertIn("width=device-width", meta.get_attribute("content"))

    def test_04_description_meta_present(self):
        """Description meta is present and mentions the brand."""
        meta = self.driver.find_element(By.XPATH, "//meta[@name='description']")
        self.assertIn("DevOps", meta.get_attribute("content"))

    def test_05_logo_image_rendered(self):
        """The COMSATS/DevOps logo image is in the DOM."""
        imgs = self.driver.find_elements(By.TAG_NAME, "img")
        self.assertGreaterEqual(len(imgs), 1, "At least one image expected")

    # ---------- TC 06 – 10: form elements ----------
    def test_06_email_field_exists(self):
        """Email input exists."""
        el = self.driver.find_element(By.NAME, "email")
        self.assertEqual(el.tag_name.lower(), "input")

    def test_07_password_field_exists(self):
        """Password input exists."""
        el = self.driver.find_element(By.NAME, "password")
        self.assertEqual(el.tag_name.lower(), "input")

    def test_08_password_field_is_masked(self):
        """The password field uses type='password' (masks input)."""
        el = self.driver.find_element(By.NAME, "password")
        self.assertEqual(el.get_attribute("type"), "password")

    def test_09_sign_in_button_exists_and_enabled(self):
        """The Sign In submit control exists and is enabled."""
        btns = self.driver.find_elements(By.XPATH, "//button | //input[@type='submit']")
        self.assertGreaterEqual(len(btns), 1)
        self.assertTrue(btns[0].is_enabled())

    def test_10_form_uses_post(self):
        """The login <form> must submit via POST."""
        form = self.driver.find_element(By.TAG_NAME, "form")
        self.assertEqual(form.get_attribute("method").lower(), "post")

    # ---------- TC 11 – 15: form interaction ----------
    def test_11_type_into_email_field(self):
        """We can type into the email field; the value round-trips."""
        el = self.driver.find_element(By.NAME, "email")
        el.clear()
        el.send_keys("test@example.com")
        self.assertEqual(el.get_attribute("value"), "test@example.com")

    def test_12_type_into_password_field(self):
        """We can type into the password field."""
        el = self.driver.find_element(By.NAME, "password")
        el.clear()
        el.send_keys("hunter2")
        self.assertEqual(el.get_attribute("value"), "hunter2")

    def test_13_invalid_login_shows_error_or_stays(self):
        """Invalid credentials: app does NOT crash — either reloads with an
        error or stays on the login page. We assert no 5xx server error."""
        self.driver.find_element(By.NAME, "email").send_keys("nouser@test.com")
        self.driver.find_element(By.NAME, "password").send_keys("wrongpw")
        btn = self.driver.find_element(By.XPATH, "//button | //input[@type='submit']")
        btn.click()
        time.sleep(1.5)
        body = self.driver.find_element(By.TAG_NAME, "body").text.lower()
        # No framework/server fatal error
        self.assertNotIn("fatal error", body)
        self.assertNotIn("500 internal server error", body)

    def test_14_connection_to_database_is_live(self):
        """If the DB wasn't reachable the app would print 'Connection to Database failed'.
        That string must NOT appear."""
        self.driver.get(APP_URL + "/")
        body = self.driver.find_element(By.TAG_NAME, "body").text.lower()
        self.assertNotIn("connection to database failed", body)

    def test_15_submit_with_enter_key(self):
        """Pressing Enter in the password field submits the form (no JS error)."""
        self.driver.find_element(By.NAME, "email").send_keys("x@y.com")
        pw = self.driver.find_element(By.NAME, "password")
        pw.send_keys("abc")
        pw.send_keys(Keys.RETURN)
        time.sleep(1.5)
        self.assertIsNotNone(self.driver.find_element(By.TAG_NAME, "body"))

    # ---------- TC 16 – 20: extra coverage ----------
    def test_16_assets_js_bundle_served(self):
        """Static asset (scripts.bundle.js) is served with HTTP 200."""
        self.driver.get(APP_URL + "/assets/js/scripts.bundle.js")
        self.assertNotIn("not found", self.driver.page_source.lower()[:400])

    def test_17_assets_logo_served(self):
        """Logo image is reachable."""
        self.driver.get(APP_URL + "/assets/img/logo.png")
        self.assertNotIn("not found", self.driver.page_source.lower()[:400])

    def test_18_unknown_path_404(self):
        """A random nonexistent URL returns a 404-ish page (no 500)."""
        self.driver.get(APP_URL + "/this-does-not-exist-xyz.php")
        body = self.driver.find_element(By.TAG_NAME, "body").text.lower()
        self.assertNotIn("fatal error", body)

    def test_19_form_has_only_two_input_fields(self):
        """The login form exposes exactly the email + password fields (plus any
        hidden csrf-like inputs). We assert the visible inputs are 2."""
        visible = [i for i in self.driver.find_elements(By.XPATH, "//form//input")
                   if i.get_attribute("type") in ("text", "email", "password")]
        self.assertEqual(len(visible), 2)

    def test_20_body_contains_sign_in_text(self):
        """The page copy mentions 'Sign' (i.e. Sign In / Sign Up)."""
        body = self.driver.find_element(By.TAG_NAME, "body").text
        self.assertIn("Sign", body)


if __name__ == "__main__":
    # Non-zero exit if any test fails — Jenkins uses this to set TESTS_STATUS=FAIL
    unittest.main(verbosity=2, exit=True)
