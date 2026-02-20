"""Step definitions for search feature."""

import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains


# Load all scenarios from the search feature file
scenarios('../features/search.feature')


@given('I am on the home page')
def i_am_on_home_page(browser, config):
    """Navigate to the home page."""
    base_url = config['environments']['dev']['base_url']
    browser.get(base_url)

    # Wait for the home page to load
    wait = WebDriverWait(browser, 10)
    wait.until(EC.presence_of_element_located((By.ID, "search-box")))


@given('I am logged in as a customer')
def i_am_logged_in_as_customer(browser, login_page):
    """Ensure user is logged in before proceeding with search."""
    # Use the login page object to perform login
    login_page.login("testuser@example.com", "SecurePassword123")

    # Verify login was successful
    wait = WebDriverWait(browser, 10)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "user-menu")))


@when(parsers.parse('I enter "{search_term}" in the search box'))
def enter_search_term(browser, search_term):
    """Enter a search term in the search box."""
    search_box = browser.find_element(By.ID, "search-box")
    search_box.clear()
    search_box.send_keys(search_term)


@when('I click the search button')
def click_search_button(browser):
    """Click the search button."""
    search_button = browser.find_element(By.ID, "search-button")
    search_button.click()


@when(parsers.parse('I apply price filter "{price_range}"'))
def apply_price_filter(browser, price_range):
    """Apply a price filter to the search results."""
    wait = WebDriverWait(browser, 10)
    price_filter = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f"[data-price-filter='{price_range}']")))
    price_filter.click()

    # Wait for results to update
    wait.until(EC.staleness_of(browser.find_element(By.CLASS_NAME, "search-results")))


@when(parsers.parse('I apply brand filter "{brand}"'))
def apply_brand_filter(browser, brand):
    """Apply a brand filter to the search results."""
    wait = WebDriverWait(browser, 10)
    brand_filter = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f"[data-brand-filter='{brand}']")))
    brand_filter.click()

    # Wait for results to update
    wait.until(EC.staleness_of(browser.find_element(By.CLASS_NAME, "search-results")))


@when(parsers.parse('I start typing "{partial_search}" in the search box'))
def start_typing_in_search_box(browser, partial_search):
    """Start typing in the search box to trigger autocomplete."""
    search_box = browser.find_element(By.ID, "search-box")
    search_box.clear()

    # Type each character with a small delay to simulate real typing
    for char in partial_search:
        search_box.send_keys(char)
        # Small delay to allow autocomplete to trigger
        browser.implicitly_wait(0.5)


@when(parsers.parse('I select "{suggestion}" from suggestions'))
def select_from_suggestions(browser, suggestion):
    """Select a suggestion from the autocomplete dropdown."""
    wait = WebDriverWait(browser, 10)
    suggestion_element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f"[data-suggestion='{suggestion}']")))
    suggestion_element.click()


@then(parsers.parse('I should see search results containing "{search_term}"'))
def verify_search_results_contain_term(browser, search_term):
    """Verify that search results contain the expected search term."""
    wait = WebDriverWait(browser, 10)
    results_container = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "search-results")))

    # Check that results are present and contain the search term
    results = browser.find_elements(By.CLASS_NAME, "product-item")
    assert len(results) > 0, "No search results found"

    # Verify at least one result contains the search term
    found_term = False
    for result in results:
        if search_term.lower() in result.text.lower():
            found_term = True
            break

    assert found_term, f"No results contain the search term: {search_term}"


@then('the results should be displayed in a grid format')
def verify_grid_format(browser):
    """Verify that results are displayed in a grid format."""
    results_container = browser.find_element(By.CLASS_NAME, "search-results")
    assert "grid-layout" in results_container.get_attribute("class")


@then('each result should contain product name, price, and image')
def verify_result_components(browser):
    """Verify each result contains necessary product information."""
    results = browser.find_elements(By.CLASS_NAME, "product-item")

    for result in results:
        # Check for product name
        name_element = result.find_element(By.CLASS_NAME, "product-name")
        assert name_element.text.strip() != "", "Product name is missing"

        # Check for price
        price_element = result.find_element(By.CLASS_NAME, "product-price")
        assert price_element.text.strip() != "", "Product price is missing"

        # Check for image
        image_element = result.find_element(By.CLASS_NAME, "product-image")
        assert image_element.get_attribute("src") != "", "Product image is missing"


@then('I should see filtered results for Samsung smartphones')
def verify_filtered_results(browser):
    """Verify that filtered results show Samsung smartphones."""
    wait = WebDriverWait(browser, 10)
    results = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "product-item")))

    for result in results:
        product_text = result.text.lower()
        assert "samsung" in product_text and "smartphone" in product_text


@then('all displayed prices should be between 100 and 500')
def verify_price_range(browser):
    """Verify all displayed prices are within the specified range."""
    price_elements = browser.find_elements(By.CLASS_NAME, "product-price")

    for price_element in price_elements:
        price_text = price_element.text.replace('$', '').replace(',', '')
        price_value = float(price_text)
        assert 100 <= price_value <= 500, f"Price {price_value} is outside the range 100-500"


@then(parsers.parse('I should see message "{message}"'))
def verify_message(browser, message):
    """Verify that a specific message is displayed."""
    wait = WebDriverWait(browser, 10)
    message_element = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "search-message")))
    assert message in message_element.text


@then('I should see suggested alternatives')
def verify_suggested_alternatives(browser):
    """Verify that suggested alternatives are displayed."""
    suggestions_container = browser.find_element(By.CLASS_NAME, "search-suggestions")
    suggestions = suggestions_container.find_elements(By.CLASS_NAME, "suggestion-item")
    assert len(suggestions) > 0, "No suggested alternatives found"


@then('I should see search suggestions dropdown')
def verify_suggestions_dropdown(browser):
    """Verify that the search suggestions dropdown is visible."""
    wait = WebDriverWait(browser, 10)
    suggestions_dropdown = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "search-suggestions-dropdown")))
    assert suggestions_dropdown.is_displayed()


@then(parsers.parse('suggestions should include "{suggestion1}", "{suggestion2}", "{suggestion3}"'))
def verify_specific_suggestions(browser, suggestion1, suggestion2, suggestion3):
    """Verify that specific suggestions are present in the dropdown."""
    suggestions = browser.find_elements(By.CLASS_NAME, "suggestion-item")
    suggestion_texts = [s.text for s in suggestions]

    expected_suggestions = [suggestion1, suggestion2, suggestion3]
    for expected in expected_suggestions:
        assert expected in suggestion_texts, f"Suggestion '{expected}' not found"


@then('the search should be executed automatically')
def verify_automatic_search_execution(browser):
    """Verify that the search was executed automatically after selection."""
    wait = WebDriverWait(browser, 10)
    results_container = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "search-results")))
    assert results_container.is_displayed()


@then('I should see relevant programming books')
def verify_programming_books_results(browser):
    """Verify that search results show relevant programming books."""
    wait = WebDriverWait(browser, 10)
    results = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "product-item")))

    found_relevant = False
    for result in results:
        result_text = result.text.lower()
        if "programming" in result_text or "c++" in result_text or "book" in result_text:
            found_relevant = True
            break

    assert found_relevant, "No relevant programming books found in results"


@then('the search term should be handled correctly')
def verify_special_characters_handled(browser):
    """Verify that special characters in search terms are handled correctly."""
    # Check that the search was executed without errors
    search_box = browser.find_element(By.ID, "search-box")
    assert "C++ programming" in search_box.get_attribute("value")

    # Check that results are displayed
    results_container = browser.find_element(By.CLASS_NAME, "search-results")
    assert results_container.is_displayed()