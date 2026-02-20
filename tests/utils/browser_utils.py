"""Browser utility functions for web automation."""

import os
import time
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import (
    TimeoutException, NoSuchElementException, WebDriverException,
    ElementNotInteractableException, StaleElementReferenceException
)


class BrowserUtils:
    """Utility class for common browser operations."""

    def __init__(self, driver, default_timeout: int = 10):
        """Initialize BrowserUtils with WebDriver instance."""
        self.driver = driver
        self.wait = WebDriverWait(driver, default_timeout)
        self.default_timeout = default_timeout
        self.logger = logging.getLogger(__name__)

    def wait_for_element_visible(self, locator: Tuple[str, str], timeout: Optional[int] = None) -> bool:
        """Wait for element to be visible."""
        timeout = timeout or self.default_timeout
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            self.logger.warning(f"Element not visible within {timeout}s: {locator}")
            return False

    def wait_for_element_clickable(self, locator: Tuple[str, str], timeout: Optional[int] = None) -> bool:
        """Wait for element to be clickable."""
        timeout = timeout or self.default_timeout
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.element_to_be_clickable(locator))
            return True
        except TimeoutException:
            self.logger.warning(f"Element not clickable within {timeout}s: {locator}")
            return False

    def wait_for_element_invisible(self, locator: Tuple[str, str], timeout: Optional[int] = None) -> bool:
        """Wait for element to become invisible."""
        timeout = timeout or self.default_timeout
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.invisibility_of_element_located(locator))
            return True
        except TimeoutException:
            self.logger.warning(f"Element still visible after {timeout}s: {locator}")
            return False

    def wait_for_text_in_element(self, locator: Tuple[str, str], text: str, timeout: Optional[int] = None) -> bool:
        """Wait for specific text to appear in element."""
        timeout = timeout or self.default_timeout
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.text_to_be_present_in_element(locator, text))
            return True
        except TimeoutException:
            self.logger.warning(f"Text '{text}' not found in element within {timeout}s: {locator}")
            return False

    def wait_for_url_contains(self, url_part: str, timeout: Optional[int] = None) -> bool:
        """Wait for URL to contain specific text."""
        timeout = timeout or self.default_timeout
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.url_contains(url_part))
            return True
        except TimeoutException:
            self.logger.warning(f"URL does not contain '{url_part}' within {timeout}s")
            return False

    def wait_for_page_title_contains(self, title_part: str, timeout: Optional[int] = None) -> bool:
        """Wait for page title to contain specific text."""
        timeout = timeout or self.default_timeout
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.title_contains(title_part))
            return True
        except TimeoutException:
            self.logger.warning(f"Page title does not contain '{title_part}' within {timeout}s")
            return False

    def safe_click(self, locator: Tuple[str, str], timeout: Optional[int] = None) -> bool:
        """Safely click an element with retries."""
        timeout = timeout or self.default_timeout
        max_attempts = 3

        for attempt in range(max_attempts):
            try:
                if self.wait_for_element_clickable(locator, timeout):
                    element = self.driver.find_element(*locator)
                    element.click()
                    self.logger.info(f"Successfully clicked element: {locator}")
                    return True
            except (ElementNotInteractableException, StaleElementReferenceException) as e:
                self.logger.warning(f"Click attempt {attempt + 1} failed: {e}")
                if attempt < max_attempts - 1:
                    time.sleep(1)
                    continue
            except Exception as e:
                self.logger.error(f"Unexpected error during click: {e}")
                break

        self.logger.error(f"Failed to click element after {max_attempts} attempts: {locator}")
        return False

    def safe_send_keys(self, locator: Tuple[str, str], text: str, clear_first: bool = True, timeout: Optional[int] = None) -> bool:
        """Safely send keys to an element."""
        timeout = timeout or self.default_timeout
        try:
            if self.wait_for_element_visible(locator, timeout):
                element = self.driver.find_element(*locator)
                if clear_first:
                    element.clear()
                element.send_keys(text)
                self.logger.info(f"Successfully sent keys to element: {locator}")
                return True
        except Exception as e:
            self.logger.error(f"Failed to send keys to element {locator}: {e}")
        return False

    def get_element_text(self, locator: Tuple[str, str], timeout: Optional[int] = None) -> Optional[str]:
        """Get text from an element."""
        timeout = timeout or self.default_timeout
        try:
            if self.wait_for_element_visible(locator, timeout):
                element = self.driver.find_element(*locator)
                return element.text
        except Exception as e:
            self.logger.error(f"Failed to get text from element {locator}: {e}")
        return None

    def get_element_attribute(self, locator: Tuple[str, str], attribute: str, timeout: Optional[int] = None) -> Optional[str]:
        """Get attribute value from an element."""
        timeout = timeout or self.default_timeout
        try:
            if self.wait_for_element_visible(locator, timeout):
                element = self.driver.find_element(*locator)
                return element.get_attribute(attribute)
        except Exception as e:
            self.logger.error(f"Failed to get attribute '{attribute}' from element {locator}: {e}")
        return None

    def is_element_present(self, locator: Tuple[str, str]) -> bool:
        """Check if element is present in DOM."""
        try:
            self.driver.find_element(*locator)
            return True
        except NoSuchElementException:
            return False

    def is_element_visible(self, locator: Tuple[str, str]) -> bool:
        """Check if element is visible on page."""
        try:
            element = self.driver.find_element(*locator)
            return element.is_displayed()
        except NoSuchElementException:
            return False

    def is_element_enabled(self, locator: Tuple[str, str]) -> bool:
        """Check if element is enabled."""
        try:
            element = self.driver.find_element(*locator)
            return element.is_enabled()
        except NoSuchElementException:
            return False

    def scroll_to_element(self, locator: Tuple[str, str]) -> bool:
        """Scroll to an element."""
        try:
            element = self.driver.find_element(*locator)
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            time.sleep(0.5)  # Allow time for scroll animation
            return True
        except Exception as e:
            self.logger.error(f"Failed to scroll to element {locator}: {e}")
            return False

    def hover_over_element(self, locator: Tuple[str, str]) -> bool:
        """Hover over an element."""
        try:
            element = self.driver.find_element(*locator)
            ActionChains(self.driver).move_to_element(element).perform()
            return True
        except Exception as e:
            self.logger.error(f"Failed to hover over element {locator}: {e}")
            return False

    def double_click_element(self, locator: Tuple[str, str]) -> bool:
        """Double click an element."""
        try:
            if self.wait_for_element_clickable(locator):
                element = self.driver.find_element(*locator)
                ActionChains(self.driver).double_click(element).perform()
                return True
        except Exception as e:
            self.logger.error(f"Failed to double click element {locator}: {e}")
        return False

    def right_click_element(self, locator: Tuple[str, str]) -> bool:
        """Right click an element."""
        try:
            if self.wait_for_element_clickable(locator):
                element = self.driver.find_element(*locator)
                ActionChains(self.driver).context_click(element).perform()
                return True
        except Exception as e:
            self.logger.error(f"Failed to right click element {locator}: {e}")
        return False

    def select_dropdown_by_text(self, locator: Tuple[str, str], text: str) -> bool:
        """Select dropdown option by visible text."""
        try:
            if self.wait_for_element_visible(locator):
                element = self.driver.find_element(*locator)
                select = Select(element)
                select.select_by_visible_text(text)
                return True
        except Exception as e:
            self.logger.error(f"Failed to select dropdown option '{text}' in {locator}: {e}")
        return False

    def select_dropdown_by_value(self, locator: Tuple[str, str], value: str) -> bool:
        """Select dropdown option by value."""
        try:
            if self.wait_for_element_visible(locator):
                element = self.driver.find_element(*locator)
                select = Select(element)
                select.select_by_value(value)
                return True
        except Exception as e:
            self.logger.error(f"Failed to select dropdown value '{value}' in {locator}: {e}")
        return False

    def get_dropdown_options(self, locator: Tuple[str, str]) -> List[str]:
        """Get all dropdown option texts."""
        try:
            if self.wait_for_element_visible(locator):
                element = self.driver.find_element(*locator)
                select = Select(element)
                return [option.text for option in select.options]
        except Exception as e:
            self.logger.error(f"Failed to get dropdown options from {locator}: {e}")
        return []

    def switch_to_frame(self, frame_locator: Tuple[str, str]) -> bool:
        """Switch to iframe by locator."""
        try:
            if self.wait_for_element_visible(frame_locator):
                frame = self.driver.find_element(*frame_locator)
                self.driver.switch_to.frame(frame)
                return True
        except Exception as e:
            self.logger.error(f"Failed to switch to frame {frame_locator}: {e}")
        return False

    def switch_to_default_content(self) -> None:
        """Switch back to default content from iframe."""
        try:
            self.driver.switch_to.default_content()
        except Exception as e:
            self.logger.error(f"Failed to switch to default content: {e}")

    def handle_alert(self, accept: bool = True) -> Optional[str]:
        """Handle JavaScript alert dialog."""
        try:
            alert = self.driver.switch_to.alert
            alert_text = alert.text
            if accept:
                alert.accept()
            else:
                alert.dismiss()
            self.logger.info(f"Handled alert: '{alert_text}', accepted: {accept}")
            return alert_text
        except Exception as e:
            self.logger.error(f"Failed to handle alert: {e}")
        return None

    def execute_javascript(self, script: str, *args) -> Any:
        """Execute JavaScript code."""
        try:
            return self.driver.execute_script(script, *args)
        except Exception as e:
            self.logger.error(f"Failed to execute JavaScript: {e}")
        return None

    def take_screenshot(self, filename: Optional[str] = None) -> str:
        """Take screenshot and return filepath."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"

        screenshot_dir = os.path.join(os.getcwd(), "screenshots")
        os.makedirs(screenshot_dir, exist_ok=True)

        filepath = os.path.join(screenshot_dir, filename)

        try:
            self.driver.save_screenshot(filepath)
            self.logger.info(f"Screenshot saved: {filepath}")
            return filepath
        except Exception as e:
            self.logger.error(f"Failed to take screenshot: {e}")
            return ""

    def get_browser_console_logs(self) -> List[Dict[str, Any]]:
        """Get browser console logs."""
        try:
            logs = self.driver.get_log('browser')
            self.logger.info(f"Retrieved {len(logs)} console log entries")
            return logs
        except Exception as e:
            self.logger.error(f"Failed to get console logs: {e}")
            return []

    def clear_browser_cache(self) -> None:
        """Clear browser cache (Chrome only)."""
        try:
            self.driver.execute_script("window.localStorage.clear();")
            self.driver.execute_script("window.sessionStorage.clear();")
            self.driver.delete_all_cookies()
            self.logger.info("Browser cache cleared")
        except Exception as e:
            self.logger.error(f"Failed to clear browser cache: {e}")

    def get_current_window_handle(self) -> str:
        """Get current window handle."""
        return self.driver.current_window_handle

    def get_all_window_handles(self) -> List[str]:
        """Get all window handles."""
        return self.driver.window_handles

    def switch_to_window(self, window_handle: str) -> bool:
        """Switch to specific window."""
        try:
            self.driver.switch_to.window(window_handle)
            return True
        except Exception as e:
            self.logger.error(f"Failed to switch to window {window_handle}: {e}")
            return False

    def close_current_window(self) -> None:
        """Close current window."""
        try:
            self.driver.close()
        except Exception as e:
            self.logger.error(f"Failed to close current window: {e}")

    def refresh_page(self) -> None:
        """Refresh the current page."""
        try:
            self.driver.refresh()
            self.logger.info("Page refreshed")
        except Exception as e:
            self.logger.error(f"Failed to refresh page: {e}")

    def navigate_back(self) -> None:
        """Navigate back in browser history."""
        try:
            self.driver.back()
            self.logger.info("Navigated back")
        except Exception as e:
            self.logger.error(f"Failed to navigate back: {e}")

    def navigate_forward(self) -> None:
        """Navigate forward in browser history."""
        try:
            self.driver.forward()
            self.logger.info("Navigated forward")
        except Exception as e:
            self.logger.error(f"Failed to navigate forward: {e}")

    def set_window_size(self, width: int, height: int) -> None:
        """Set browser window size."""
        try:
            self.driver.set_window_size(width, height)
            self.logger.info(f"Window size set to {width}x{height}")
        except Exception as e:
            self.logger.error(f"Failed to set window size: {e}")

    def maximize_window(self) -> None:
        """Maximize browser window."""
        try:
            self.driver.maximize_window()
            self.logger.info("Window maximized")
        except Exception as e:
            self.logger.error(f"Failed to maximize window: {e}")