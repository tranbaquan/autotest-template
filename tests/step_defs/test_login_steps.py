"""Step definitions for login feature."""

import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# Load all scenarios from the login feature file
scenarios('../features/login.feature')


@given('I am on the login page')
def i_am_on_login_page(browser, config):
    """Navigate to the login page."""
    base_url = config['environments']['dev']['base_url']
    login_url = f"{base_url}/login"
    browser.get(login_url)

    # Wait for the login page to load
    wait = WebDriverWait(browser, 10)
    wait.until(EC.presence_of_element_located((By.ID, "login-form")))


@when(parsers.parse('I enter valid username "{username}"'))
def enter_valid_username(browser, username):
    """Enter a valid username in the username field."""
    username_field = browser.find_element(By.ID, "username")
    username_field.clear()
    username_field.send_keys(username)


@when(parsers.parse('I enter valid password "{password}"'))
def enter_valid_password(browser, password):
    """Enter a valid password in the password field."""
    password_field = browser.find_element(By.ID, "password")
    password_field.clear()
    password_field.send_keys(password)


@when(parsers.parse('I enter invalid username "{username}"'))
def enter_invalid_username(browser, username):
    """Enter an invalid username in the username field."""
    username_field = browser.find_element(By.ID, "username")
    username_field.clear()
    username_field.send_keys(username)


@when(parsers.parse('I enter invalid password "{password}"'))
def enter_invalid_password(browser, password):
    """Enter an invalid password in the password field."""
    password_field = browser.find_element(By.ID, "password")
    password_field.clear()
    password_field.send_keys(password)


@when(parsers.parse('I enter username "{username}"'))
def enter_username(browser, username):
    """Enter username (can be empty)."""
    username_field = browser.find_element(By.ID, "username")
    username_field.clear()
    if username:
        username_field.send_keys(username)


@when(parsers.parse('I enter password "{password}"'))
def enter_password(browser, password):
    """Enter password (can be empty)."""
    password_field = browser.find_element(By.ID, "password")
    password_field.clear()
    if password:
        password_field.send_keys(password)


@when('I click the login button')
def click_login_button(browser):
    """Click the login button."""
    login_button = browser.find_element(By.ID, "login-button")
    login_button.click()


@when('I attempt to login with invalid credentials 5 times')
def attempt_login_multiple_times(browser):
    """Attempt login with invalid credentials multiple times."""
    for i in range(5):
        username_field = browser.find_element(By.ID, "username")
        password_field = browser.find_element(By.ID, "password")
        login_button = browser.find_element(By.ID, "login-button")

        username_field.clear()
        password_field.clear()
        username_field.send_keys("invalid@example.com")
        password_field.send_keys("wrongpassword")
        login_button.click()

        # Wait for error message to appear
        wait = WebDriverWait(browser, 5)
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "error-message")))


@then('I should be redirected to the dashboard')
def verify_dashboard_redirect(browser):
    """Verify that user is redirected to dashboard."""
    wait = WebDriverWait(browser, 10)
    wait.until(EC.url_contains("/dashboard"))
    assert "/dashboard" in browser.current_url


@then(parsers.parse('I should see the welcome message "{message}"'))
def verify_welcome_message(browser, message):
    """Verify the welcome message is displayed."""
    wait = WebDriverWait(browser, 10)
    welcome_element = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "welcome-message")))
    assert message in welcome_element.text


@then(parsers.parse('I should see an error message "{message}"'))
def verify_error_message(browser, message):
    """Verify that an error message is displayed."""
    wait = WebDriverWait(browser, 10)
    error_element = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "error-message")))
    assert message in error_element.text


@then('I should remain on the login page')
def verify_still_on_login_page(browser):
    """Verify that user remains on the login page."""
    assert "/login" in browser.current_url


@then(parsers.parse('I should see validation error "{error_message}"'))
def verify_validation_error(browser, error_message):
    """Verify that a validation error is displayed."""
    wait = WebDriverWait(browser, 10)
    validation_error = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "validation-error")))
    assert error_message in validation_error.text


@then('the account should be locked')
def verify_account_locked(browser):
    """Verify that the account is locked."""
    wait = WebDriverWait(browser, 10)
    locked_message = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "account-locked")))
    assert locked_message.is_displayed()


@then(parsers.parse('I should see error message "{message}"'))
def verify_generic_error_message(browser, message):
    """Verify generic error message."""
    wait = WebDriverWait(browser, 10)
    error_element = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "error-message")))
    assert message in error_element.text