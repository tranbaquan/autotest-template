"""Login page object containing login-specific functionality."""

from selenium.webdriver.common.by import By
from tests.pages.base_page import BasePage


class LoginPage(BasePage):
    """Login page object for handling login-related interactions."""

    # Locators
    LOGIN_FORM = (By.ID, "login-form")
    USERNAME_FIELD = (By.ID, "username")
    PASSWORD_FIELD = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CLASS_NAME, "error-message")
    VALIDATION_ERROR = (By.CLASS_NAME, "validation-error")
    ACCOUNT_LOCKED_MESSAGE = (By.CLASS_NAME, "account-locked")
    FORGOT_PASSWORD_LINK = (By.ID, "forgot-password-link")
    REMEMBER_ME_CHECKBOX = (By.ID, "remember-me")
    SIGN_UP_LINK = (By.ID, "sign-up-link")

    def __init__(self, driver):
        """Initialize the login page."""
        super().__init__(driver)
        self.url_path = "/login"

    def navigate_to_login_page(self, base_url):
        """Navigate to the login page."""
        login_url = f"{base_url}{self.url_path}"
        self.driver.get(login_url)
        self.wait_for_page_load()
        self.logger.info(f"Navigated to login page: {login_url}")

    def wait_for_page_load(self):
        """Wait for the login page to load completely."""
        self.wait_for_visible(self.LOGIN_FORM)
        self.logger.info("Login page loaded successfully")

    def enter_username(self, username):
        """Enter username in the username field."""
        self.enter_text(self.USERNAME_FIELD, username)

    def enter_password(self, password):
        """Enter password in the password field."""
        self.enter_text(self.PASSWORD_FIELD, password)

    def click_login_button(self):
        """Click the login button."""
        self.click_element(self.LOGIN_BUTTON)

    def login(self, username, password):
        """Perform complete login operation."""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login_button()
        self.logger.info(f"Attempted login with username: {username}")

    def get_error_message(self):
        """Get the error message text."""
        try:
            return self.get_text(self.ERROR_MESSAGE)
        except:
            return None

    def get_validation_error(self):
        """Get the validation error message text."""
        try:
            return self.get_text(self.VALIDATION_ERROR)
        except:
            return None

    def get_account_locked_message(self):
        """Get the account locked message text."""
        try:
            return self.get_text(self.ACCOUNT_LOCKED_MESSAGE)
        except:
            return None

    def is_error_displayed(self):
        """Check if any error message is displayed."""
        return (self.is_element_visible(self.ERROR_MESSAGE) or
                self.is_element_visible(self.VALIDATION_ERROR) or
                self.is_element_visible(self.ACCOUNT_LOCKED_MESSAGE))

    def click_forgot_password(self):
        """Click the forgot password link."""
        self.click_element(self.FORGOT_PASSWORD_LINK)

    def check_remember_me(self):
        """Check the remember me checkbox."""
        checkbox = self.find_element(self.REMEMBER_ME_CHECKBOX)
        if not checkbox.is_selected():
            checkbox.click()
        self.logger.info("Remember me checkbox checked")

    def uncheck_remember_me(self):
        """Uncheck the remember me checkbox."""
        checkbox = self.find_element(self.REMEMBER_ME_CHECKBOX)
        if checkbox.is_selected():
            checkbox.click()
        self.logger.info("Remember me checkbox unchecked")

    def click_sign_up_link(self):
        """Click the sign up link."""
        self.click_element(self.SIGN_UP_LINK)

    def clear_username(self):
        """Clear the username field."""
        username_field = self.find_element(self.USERNAME_FIELD)
        username_field.clear()

    def clear_password(self):
        """Clear the password field."""
        password_field = self.find_element(self.PASSWORD_FIELD)
        password_field.clear()

    def clear_all_fields(self):
        """Clear both username and password fields."""
        self.clear_username()
        self.clear_password()

    def get_username_value(self):
        """Get the current value in the username field."""
        return self.get_attribute(self.USERNAME_FIELD, "value")

    def get_password_value(self):
        """Get the current value in the password field."""
        return self.get_attribute(self.PASSWORD_FIELD, "value")

    def is_login_button_enabled(self):
        """Check if the login button is enabled."""
        button = self.find_element(self.LOGIN_BUTTON)
        return button.is_enabled()

    def is_on_login_page(self):
        """Verify that we are currently on the login page."""
        return self.url_path in self.get_current_url() and self.is_element_visible(self.LOGIN_FORM)

    def wait_for_login_completion(self, expected_url_part="/dashboard"):
        """Wait for login to complete by checking for URL change."""
        from selenium.webdriver.support import expected_conditions as EC
        self.wait.until(EC.url_contains(expected_url_part))
        self.logger.info("Login completed successfully")