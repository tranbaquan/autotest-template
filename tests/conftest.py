"""Pytest configuration and fixtures for BDD automation tests."""

import pytest
import logging
import os
import yaml
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions

# Import page objects
from tests.pages.login_page import LoginPage
from tests.pages.home_page import HomePage
from tests.pages.product_page import ProductPage
from tests.pages.shopping_cart_page import ShoppingCartPage

# Import API utilities
from tests.utils.api_helper import APIHelper


def pytest_configure(config):
    """Configure pytest with custom settings."""
    # Create reports directory if it doesn't exist
    os.makedirs("reports", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    os.makedirs("screenshots", exist_ok=True)

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'logs/test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
            logging.StreamHandler()
        ]
    )


def pytest_addoption(parser):
    """Add command line options for pytest."""
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        help="Browser to run tests on (chrome, firefox, edge)"
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run tests in headless mode"
    )
    parser.addoption(
        "--env",
        action="store",
        default="dev",
        help="Environment to run tests against (dev, staging, prod)"
    )
    parser.addoption(
        "--window-size",
        action="store",
        default="1920,1080",
        help="Browser window size"
    )


@pytest.fixture(scope="session")
def config(request):
    """Load and provide configuration from config.yaml."""
    config_path = os.path.join(os.path.dirname(__file__), "..", "config", "config.yaml")

    with open(config_path, 'r') as file:
        config_data = yaml.safe_load(file)

    # Override config with command line options
    browser = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")
    env = request.config.getoption("--env")
    window_size = request.config.getoption("--window-size")

    config_data['browser']['default'] = browser
    config_data['browser']['headless'] = headless
    config_data['browser']['window_size'] = window_size
    config_data['current_env'] = env

    return config_data


@pytest.fixture(scope="function")
def browser(request, config):
    """Create and provide WebDriver instance."""
    browser_name = config['browser']['default'].lower()
    headless = config['browser']['headless']
    window_size = config['browser']['window_size']

    driver = None

    try:
        if browser_name == "chrome":
            driver = _create_chrome_driver(headless, window_size)
        elif browser_name == "firefox":
            driver = _create_firefox_driver(headless, window_size)
        elif browser_name == "edge":
            driver = _create_edge_driver(headless, window_size)
        else:
            raise ValueError(f"Unsupported browser: {browser_name}")

        # Configure timeouts
        driver.implicitly_wait(config['browser']['timeout']['implicit'])
        driver.set_page_load_timeout(config['browser']['timeout']['page_load'])

        # Maximize window if not headless and no specific size set
        if not headless and window_size == "1920,1080":
            driver.maximize_window()

        yield driver

    finally:
        if driver:
            # Take screenshot on test failure
            if request.node.rep_call.failed if hasattr(request.node, 'rep_call') else False:
                _take_failure_screenshot(driver, request.node.name)

            driver.quit()


def _create_chrome_driver(headless, window_size):
    """Create Chrome WebDriver with options."""
    options = ChromeOptions()

    if headless:
        options.add_argument("--headless")

    # Common Chrome options for stability
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-web-security")
    options.add_argument("--allow-running-insecure-content")
    options.add_argument(f"--window-size={window_size}")

    # Disable notification popups
    prefs = {"profile.default_content_setting_values.notifications": 2}
    options.add_experimental_option("prefs", prefs)

    service = ChromeService(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


def _create_firefox_driver(headless, window_size):
    """Create Firefox WebDriver with options."""
    options = FirefoxOptions()

    if headless:
        options.add_argument("--headless")

    options.add_argument(f"--width={window_size.split(',')[0]}")
    options.add_argument(f"--height={window_size.split(',')[1]}")

    service = FirefoxService(GeckoDriverManager().install())
    return webdriver.Firefox(service=service, options=options)


def _create_edge_driver(headless, window_size):
    """Create Edge WebDriver with options."""
    options = EdgeOptions()

    if headless:
        options.add_argument("--headless")

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"--window-size={window_size}")

    service = EdgeService(EdgeChromiumDriverManager().install())
    return webdriver.Edge(service=service, options=options)


def _take_failure_screenshot(driver, test_name):
    """Take a screenshot when a test fails."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshots/failed_{test_name}_{timestamp}.png"

    try:
        driver.save_screenshot(filename)
        logging.info(f"Failure screenshot saved: {filename}")
    except Exception as e:
        logging.error(f"Failed to take screenshot: {str(e)}")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test results for screenshot on failure."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture(scope="function")
def login_page(browser):
    """Provide LoginPage object."""
    return LoginPage(browser)


@pytest.fixture(scope="function")
def home_page(browser):
    """Provide HomePage object."""
    return HomePage(browser)


@pytest.fixture(scope="function")
def product_page(browser):
    """Provide ProductPage object."""
    return ProductPage(browser)


@pytest.fixture(scope="function")
def shopping_cart_page(browser):
    """Provide ShoppingCartPage object."""
    return ShoppingCartPage(browser)


# API Testing fixtures
@pytest.fixture(scope="function")
def api_helper():
    """Provide APIHelper instance for API testing."""
    return APIHelper()


@pytest.fixture(scope="function")
def api_helper_with_base_url(config):
    """Provide APIHelper instance with base URL configured."""
    env = config.get('current_env', 'dev')
    base_url = config.get('environments', {}).get(env, {}).get('api_url', '')

    if not base_url:
        # Fallback to default JSONPlaceholder API
        base_url = "https://jsonplaceholder.typicode.com"

    return APIHelper(base_url=base_url)


@pytest.fixture(scope="function")
def logged_in_user(browser, login_page, config):
    """Fixture to provide a logged-in user session."""
    env = config['current_env']
    base_url = config['environments'][env]['base_url']

    # Navigate to login page
    login_page.navigate_to_login_page(base_url)

    # Perform login with test credentials
    test_username = "testuser@example.com"
    test_password = "SecurePassword123"

    login_page.login(test_username, test_password)
    login_page.wait_for_login_completion()

    return {
        'username': test_username,
        'password': test_password
    }


@pytest.fixture(scope="session")
def test_data():
    """Provide test data for scenarios."""
    return {
        'valid_users': [
            {'username': 'testuser@example.com', 'password': 'SecurePassword123'},
            {'username': 'admin@example.com', 'password': 'AdminPass456'}
        ],
        'invalid_users': [
            {'username': 'invalid@example.com', 'password': 'wrongpassword'},
            {'username': 'nonexistent@example.com', 'password': 'password123'}
        ],
        'products': [
            {'name': 'laptop', 'category': 'electronics'},
            {'name': 'smartphone', 'category': 'electronics'},
            {'name': 'wireless headphones', 'category': 'electronics'},
            {'name': 'keyboard', 'category': 'accessories'},
            {'name': 'mouse', 'category': 'accessories'}
        ],
        'search_terms': [
            'laptop',
            'smartphone',
            'wireless headphones',
            'C++ programming'
        ]
    }


@pytest.fixture(autouse=True)
def setup_test_logging(request):
    """Set up logging for each test."""
    test_name = request.node.name
    logging.info(f"Starting test: {test_name}")

    def teardown():
        logging.info(f"Finished test: {test_name}")

    request.addfinalizer(teardown)


# BDD specific fixtures
@pytest.fixture
def step_definitions():
    """Fixture to make step definitions available."""
    pass


# Utility fixtures
@pytest.fixture
def wait_time():
    """Provide standard wait time for explicit waits."""
    return 10


@pytest.fixture
def base_url(config):
    """Provide base URL for the current environment."""
    env = config['current_env']
    return config['environments'][env]['base_url']


# Cleanup fixtures
@pytest.fixture(scope="session", autouse=True)
def cleanup_old_files():
    """Clean up old test artifacts at the start of test session."""
    import glob

    # Clean up old screenshots (keep only last 10)
    screenshots = glob.glob("screenshots/*.png")
    screenshots.sort(key=os.path.getctime)
    for old_screenshot in screenshots[:-10]:
        try:
            os.remove(old_screenshot)
        except:
            pass

    # Clean up old log files (keep only last 5)
    log_files = glob.glob("logs/*.log")
    log_files.sort(key=os.path.getctime)
    for old_log in log_files[:-5]:
        try:
            os.remove(old_log)
        except:
            pass

    yield