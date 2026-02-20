# BDD Automation Testing Framework

## Overview
This is a comprehensive BDD (Behavior Driven Development) automation testing framework built with Python, pytest-bdd, and Selenium. The framework follows industry best practices with Page Object Model design pattern, configurable environments, and detailed reporting.

## Features

- **BDD Testing**: Uses Gherkin syntax for readable test scenarios
- **Cross-Browser Support**: Chrome, Firefox, and Edge for UI tests
- **API Testing**: Comprehensive REST API testing with validation
- **Page Object Model**: Maintainable and reusable page objects
- **Configurable Environments**: Easy switching between dev, staging, and prod
- **Data Models**: Pydantic models for API response validation
- **Comprehensive Reporting**: HTML, JSON, and CSV reports
- **Screenshot on Failure**: Automatic screenshots when tests fail
- **Parallel Execution**: Run tests in parallel for faster execution
- **Utility Helpers**: Data generation, configuration management, browser and API utilities

## Project Structure

```
autotest/
├── config/
│   └── config.yaml                 # Configuration settings
├── tests/
│   ├── features/                   # Gherkin feature files
│   │   ├── login.feature           # UI: Login scenarios
│   │   ├── search.feature          # UI: Search scenarios
│   │   ├── shopping_cart.feature   # UI: Shopping cart scenarios
│   │   ├── api_comments.feature    # API: Comments testing
│   │   └── api_posts.feature       # API: Posts testing
│   ├── step_defs/                  # Step definitions
│   │   ├── test_login_steps.py     # UI: Login step definitions
│   │   ├── test_search_steps.py    # UI: Search step definitions
│   │   ├── test_shopping_cart_steps.py # UI: Cart step definitions
│   │   ├── test_api_comments_steps.py  # API: Comments step definitions
│   │   └── test_api_posts_steps.py     # API: Posts step definitions
│   ├── pages/                      # Page Object Model (UI)
│   │   ├── base_page.py
│   │   ├── login_page.py
│   │   ├── home_page.py
│   │   ├── product_page.py
│   │   └── shopping_cart_page.py
│   ├── api_models/                 # API response models
│   │   ├── base_models.py          # Pydantic models for API validation
│   │   └── __init__.py
│   ├── utils/                      # Utility modules
│   │   ├── config_helper.py        # Configuration management
│   │   ├── data_helper.py          # Test data generation
│   │   ├── browser_utils.py        # Browser utilities
│   │   ├── api_helper.py           # API testing utilities
│   │   └── reporting_helper.py     # Test reporting
│   ├── data/                       # Test data files
│   │   └── api_test_data.json      # API test data
│   └── conftest.py                 # Pytest configuration
├── reports/                        # Test reports
├── logs/                          # Test logs
├── screenshots/                   # Failure screenshots
├── requirements.txt               # Python dependencies
├── pyproject.toml                # Project configuration
└── README.md                     # This file
```

## Quick Start with JSONPlaceholder API

To test the specific endpoint you mentioned:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the JSONPlaceholder comments API test
pytest tests/features/api_comments.feature::get_all_comments_for_a_specific_post -v

# Or run all API tests
pytest -m api

# Test the endpoint manually using curl (as you showed)
curl -X GET "https://jsonplaceholder.typicode.com/comments?postId=1"
```

## Installation

### Prerequisites
- Python 3.12 or higher
- pip package manager
- Git (optional, for version control)

### Setup Steps

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd autotest
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv

   # Activate virtual environment
   # On Windows:
   .venv\Scripts\activate

   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   # OR
   pip install -e .
   ```

4. **Verify installation**
   ```bash
   pytest --version
   pytest-bdd --version
   ```

## Configuration

### Environment Configuration
Edit `config/config.yaml` to configure different environments:

```yaml
environments:
  dev:
    base_url: "https://dev-example.com"
    api_url: "https://dev-api-example.com"
  staging:
    base_url: "https://staging-example.com"
    api_url: "https://staging-api-example.com"
  prod:
    base_url: "https://example.com"
    api_url: "https://api-example.com"
```

### Browser Configuration
Configure browser settings in `config.yaml`:

```yaml
browser:
  default: chrome                    # chrome, firefox, edge
  headless: false                   # true for headless execution
  window_size: "1920,1080"         # browser window size
  timeout:
    implicit: 10                    # implicit wait timeout
    explicit: 30                    # explicit wait timeout
    page_load: 60                   # page load timeout
```

## Running Tests

### Basic Commands

```bash
# Run all tests
pytest

# Run tests with specific tags
pytest -m smoke
pytest -m regression

# Run specific feature
pytest tests/features/login.feature

# Run with specific browser
pytest --browser=firefox

# Run in headless mode
pytest --headless

# Run against specific environment
pytest --env=staging

# Run tests in parallel
pytest -n 4
```

### Advanced Options

```bash
# Generate HTML report
pytest --html=reports/report.html --self-contained-html

# Run with Allure reporting
pytest --alluredir=reports/allure-results

# Verbose output
pytest -v

# Stop on first failure
pytest -x

# Show local variables on failure
pytest -l

# Custom window size
pytest --window-size=1366,768
```

### Example Test Execution

```bash
# Run smoke tests in Chrome against dev environment
pytest -m smoke --browser=chrome --env=dev

# Run all tests in headless Firefox with HTML report
pytest --browser=firefox --headless --html=reports/report.html

# Run shopping cart tests in parallel
pytest tests/features/shopping_cart.feature -n 2

# Run API tests only
pytest -m api

# Run specific API feature
pytest tests/features/api_comments.feature
```

## Writing Tests

### Creating Feature Files

Create `.feature` files in `tests/features/` using Gherkin syntax:

```gherkin
@smoke @ui
Feature: User Login
  As a user
  I want to be able to login to the application
  So that I can access my account

  Background:
    Given I am on the login page

  @positive
  Scenario: Successful login with valid credentials
    When I enter valid username "testuser@example.com"
    And I enter valid password "SecurePassword123"
    And I click the login button
    Then I should be redirected to the dashboard
    And I should see the welcome message "Welcome, Test User"

  @negative
  Scenario: Login fails with invalid credentials
    When I enter invalid username "invalid@example.com"
    And I enter invalid password "wrongpassword"
    And I click the login button
    Then I should see an error message "Invalid username or password"
    And I should remain on the login page
```

### Implementing Step Definitions

Create step definitions in `tests/step_defs/`:

```python
from pytest_bdd import scenarios, given, when, then, parsers
from selenium.webdriver.common.by import By

# Load scenarios
scenarios('../features/login.feature')

@given('I am on the login page')
def i_am_on_login_page(browser, config):
    browser.get(f"{config['environments']['dev']['base_url']}/login")

@when(parsers.parse('I enter valid username "{username}"'))
def enter_username(browser, username):
    browser.find_element(By.ID, "username").send_keys(username)

@then('I should be redirected to the dashboard')
def verify_dashboard_redirect(browser):
    assert "/dashboard" in browser.current_url
```

### Creating Page Objects

Create page objects in `tests/pages/`:

```python
from selenium.webdriver.common.by import By
from tests.pages.base_page import BasePage

class LoginPage(BasePage):
    # Locators
    USERNAME_FIELD = (By.ID, "username")
    PASSWORD_FIELD = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")

    def login(self, username, password):
        self.enter_text(self.USERNAME_FIELD, username)
        self.enter_text(self.PASSWORD_FIELD, password)
        self.click_element(self.LOGIN_BUTTON)
```

## API Testing

### API Feature Files

Create API feature files for testing REST APIs:

```gherkin
@api @regression
Feature: Comments API Testing
  As a developer
  I want to test the Comments API endpoints
  So that I can ensure the API functions correctly

  Background:
    Given the API base URL is "https://jsonplaceholder.typicode.com"

  @positive @smoke
  Scenario: Get all comments for a specific post
    When I send a GET request to "/comments" with parameter "postId" as "1"
    Then the response status code should be 200
    And the response should be a JSON array
    And the response should contain at least 1 comment
    And each comment should have the following fields:
      | field  | type    |
      | postId | integer |
      | id     | integer |
      | name   | string  |
      | email  | string  |
      | body   | string  |

  @positive @crud
  Scenario: Create a new post
    Given I have a new post with the following data:
      | field  | value                    |
      | title  | Test Post Title          |
      | body   | This is a test post body |
      | userId | 1                        |
    When I send a POST request to "/posts" with the post data
    Then the response status code should be 201
    And the response should be a JSON object
    And the response should have field "title" with value containing text
```

### API Step Definitions

API step definitions handle HTTP requests and response validation:

```python
from pytest_bdd import scenarios, given, when, then, parsers
from tests.utils.api_helper import APIHelper

scenarios('../features/api_comments.feature')

@given(parsers.parse('the API base URL is "{base_url}"'))
def set_api_base_url(api_helper, base_url):
    api_helper.set_base_url(base_url)

@when(parsers.parse('I send a GET request to "{endpoint}"'))
def send_get_request(api_helper, endpoint):
    response = api_helper.get(endpoint)
    api_helper.last_response = response

@then(parsers.parse('the response status code should be {status_code:d}'))
def verify_status_code(api_helper, status_code):
    assert api_helper.validate_status_code(status_code)
```

### API Models and Validation

Use Pydantic models for API response validation:

```python
from tests.api_models.base_models import CommentModel, APIResponseValidator

# Validate single comment
comment_data = {"postId": 1, "id": 1, "name": "test", "email": "test@example.com", "body": "test body"}
comment = CommentModel(**comment_data)

# Validate multiple comments
validator = APIResponseValidator()
validated_comments = validator.validate_list_items(response_data, 'comment')
```

### API Test Execution

```bash
# Run all API tests
pytest -m api

# Run API tests with verbose output
pytest -m api -v

# Run specific API scenarios
pytest -m "api and smoke"
pytest -m "api and crud"

# Run API tests against different environment
pytest -m api --env=staging

# Run API tests with performance validation
pytest -m "api and performance"

# Generate API test report
pytest -m api --html=reports/api_report.html
```

## Test Data Management

### Using Data Helper

```python
from tests.utils.data_helper import DataHelper

# Generate test data
data_helper = DataHelper()
user_data = data_helper.generate_user_data()
product_data = data_helper.generate_product_data(count=5)

# Load test credentials
credentials = data_helper.get_test_credentials("admin")
```

### Test Data Files

Create JSON or CSV files in `tests/data/`:

```json
{
  "users": [
    {
      "username": "testuser@example.com",
      "password": "SecurePassword123",
      "role": "standard"
    }
  ],
  "products": [
    {
      "name": "Test Product",
      "price": 99.99,
      "category": "Electronics"
    }
  ]
}
```

## Reporting

### HTML Reports
Generate HTML reports using pytest-html:

```bash
pytest --html=reports/report.html --self-contained-html
```

### Allure Reports
Generate Allure reports for advanced reporting:

```bash
# Generate test results
pytest --alluredir=reports/allure-results

# Serve Allure report
allure serve reports/allure-results
```

### Custom Reports
The framework includes a custom reporting helper:

```python
from tests.utils.reporting_helper import ReportingHelper

reporting = ReportingHelper()
reporting.initialize_session({'browser': 'chrome', 'environment': 'dev'})

# Add test results
reporting.add_test_result({
    'test_name': 'test_login',
    'status': 'passed',
    'duration': 2.5,
    'feature': 'Login'
})

# Generate reports
reporting.save_html_report()
reporting.save_json_report()
```

## Utilities

### Configuration Helper
```python
from tests.utils.config_helper import get_config, get_base_url

config = get_config()
base_url = get_base_url('dev')
```

### Browser Utils
```python
from tests.utils.browser_utils import BrowserUtils

browser_utils = BrowserUtils(driver)
browser_utils.safe_click((By.ID, "button"))
browser_utils.wait_for_element_visible((By.CLASS_NAME, "message"))
```

### API Helper
```python
from tests.utils.api_helper import APIHelper

# Initialize API helper
api = APIHelper("https://jsonplaceholder.typicode.com")

# Make requests
response = api.get("/comments", params={"postId": 1})
response = api.post("/posts", json_data={"title": "Test", "body": "Content", "userId": 1})

# Validate responses
assert api.validate_status_code(200)
assert api.validate_field_type("email", str)
assert api.validate_response_time(2000)  # max 2 seconds

# Print response details for debugging
api.print_response_summary()
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: BDD Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v2

    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.12

    - name: Install dependencies
      run: |
        pip install -r requirements.txt

    - name: Run tests
      run: |
        pytest --browser=chrome --headless --html=reports/report.html

    - name: Upload test results
      uses: actions/upload-artifact@v2
      if: always()
      with:
        name: test-results
        path: reports/
```

### Jenkins Pipeline Example

```groovy
pipeline {
    agent any

    stages {
        stage('Setup') {
            steps {
                sh 'python -m venv venv'
                sh 'source venv/bin/activate && pip install -r requirements.txt'
            }
        }

        stage('Test') {
            steps {
                sh 'source venv/bin/activate && pytest --browser=chrome --headless --html=reports/report.html'
            }
        }

        stage('Report') {
            steps {
                publishHTML([
                    allowMissing: false,
                    alwaysLinkToLastBuild: true,
                    keepAll: true,
                    reportDir: 'reports',
                    reportFiles: 'report.html',
                    reportName: 'BDD Test Report'
                ])
            }
        }
    }
}
```

## Best Practices

### Test Organization
- Group related scenarios in feature files
- Use descriptive scenario names
- Implement reusable step definitions
- Follow the Page Object Model pattern

### Configuration Management
- Use environment-specific configurations
- Keep sensitive data in environment variables
- Maintain separate configs for different test environments

### Error Handling
- Implement proper waits and timeouts
- Use try-catch blocks for unstable elements
- Take screenshots on test failures
- Log detailed error information

### Code Quality
- Follow PEP 8 style guidelines
- Write clear and concise code
- Add docstrings to functions and classes
- Use meaningful variable and function names

## Troubleshooting

### Common Issues

1. **WebDriver Issues**
   ```bash
   # Update webdriver-manager
   pip install --upgrade webdriver-manager
   ```

2. **Element Not Found**
   - Check element locators
   - Increase wait timeouts
   - Verify page load completion

3. **Configuration Issues**
   - Verify config.yaml syntax
   - Check file paths
   - Ensure environment variables are set

4. **Import Errors**
   - Check Python path
   - Verify package installations
   - Use absolute imports

### Debug Mode
Run tests with debug information:

```bash
pytest -s -v --log-cli-level=DEBUG
```

### Screenshots and Logs
Check the following directories for debugging:
- `screenshots/` - Failure screenshots
- `logs/` - Detailed test logs
- `reports/` - Test execution reports

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions and support:
- Create an issue in the repository
- Check the documentation
- Review existing issues and discussions

---

*Happy Testing! 🚀*