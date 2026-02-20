"""Base page class containing common functionality for all pages."""

from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging


class BasePage:
    """Base page class with common functionality."""

    def __init__(self, driver):
        """Initialize the base page with WebDriver instance."""
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.logger = logging.getLogger(__name__)

    def find_element(self, locator, timeout=10):
        """Find a single element with explicit wait."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            return wait.until(EC.presence_of_element_located(locator))
        except TimeoutException:
            self.logger.error(f"Element not found: {locator}")
            raise

    def find_elements(self, locator, timeout=10):
        """Find multiple elements with explicit wait."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.presence_of_element_located(locator))
            return self.driver.find_elements(*locator)
        except TimeoutException:
            self.logger.error(f"Elements not found: {locator}")
            return []

    def click_element(self, locator, timeout=10):
        """Click an element with explicit wait."""
        element = self.wait_for_clickable(locator, timeout)
        element.click()
        self.logger.info(f"Clicked element: {locator}")

    def enter_text(self, locator, text, timeout=10):
        """Enter text into an input field."""
        element = self.find_element(locator, timeout)
        element.clear()
        element.send_keys(text)
        self.logger.info(f"Entered text '{text}' into element: {locator}")

    def get_text(self, locator, timeout=10):
        """Get text from an element."""
        element = self.find_element(locator, timeout)
        text = element.text
        self.logger.info(f"Got text '{text}' from element: {locator}")
        return text

    def get_attribute(self, locator, attribute, timeout=10):
        """Get an attribute value from an element."""
        element = self.find_element(locator, timeout)
        value = element.get_attribute(attribute)
        self.logger.info(f"Got attribute '{attribute}' value '{value}' from element: {locator}")
        return value

    def wait_for_clickable(self, locator, timeout=10):
        """Wait for an element to be clickable."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            return wait.until(EC.element_to_be_clickable(locator))
        except TimeoutException:
            self.logger.error(f"Element not clickable: {locator}")
            raise

    def wait_for_visible(self, locator, timeout=10):
        """Wait for an element to be visible."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            return wait.until(EC.visibility_of_element_located(locator))
        except TimeoutException:
            self.logger.error(f"Element not visible: {locator}")
            raise

    def wait_for_invisible(self, locator, timeout=10):
        """Wait for an element to be invisible."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            return wait.until(EC.invisibility_of_element_located(locator))
        except TimeoutException:
            self.logger.error(f"Element still visible: {locator}")
            raise

    def wait_for_text_in_element(self, locator, text, timeout=10):
        """Wait for specific text to appear in an element."""
        try:
            wait = WebDriverWait(self.driver, timeout)
            return wait.until(EC.text_to_be_present_in_element(locator, text))
        except TimeoutException:
            self.logger.error(f"Text '{text}' not found in element: {locator}")
            raise

    def is_element_present(self, locator, timeout=5):
        """Check if an element is present on the page."""
        try:
            self.find_element(locator, timeout)
            return True
        except TimeoutException:
            return False

    def is_element_visible(self, locator, timeout=5):
        """Check if an element is visible on the page."""
        try:
            self.wait_for_visible(locator, timeout)
            return True
        except TimeoutException:
            return False

    def scroll_to_element(self, locator, timeout=10):
        """Scroll to an element on the page."""
        element = self.find_element(locator, timeout)
        self.driver.execute_script("arguments[0].scrollIntoView();", element)
        self.logger.info(f"Scrolled to element: {locator}")

    def hover_over_element(self, locator, timeout=10):
        """Hover over an element."""
        element = self.find_element(locator, timeout)
        ActionChains(self.driver).move_to_element(element).perform()
        self.logger.info(f"Hovered over element: {locator}")

    def take_screenshot(self, filename):
        """Take a screenshot and save it to the specified path."""
        self.driver.save_screenshot(filename)
        self.logger.info(f"Screenshot saved: {filename}")

    def get_current_url(self):
        """Get the current URL."""
        return self.driver.current_url

    def get_page_title(self):
        """Get the page title."""
        return self.driver.title

    def refresh_page(self):
        """Refresh the current page."""
        self.driver.refresh()
        self.logger.info("Page refreshed")

    def navigate_back(self):
        """Navigate back to the previous page."""
        self.driver.back()
        self.logger.info("Navigated back")

    def switch_to_window(self, window_handle):
        """Switch to a different browser window."""
        self.driver.switch_to.window(window_handle)
        self.logger.info(f"Switched to window: {window_handle}")

    def execute_javascript(self, script, *args):
        """Execute JavaScript code."""
        return self.driver.execute_script(script, *args)