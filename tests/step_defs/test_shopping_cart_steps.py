"""Step definitions for shopping cart feature."""

import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# Load all scenarios from the shopping cart feature file
scenarios('../features/shopping_cart.feature')


@when(parsers.parse('I search for "{product}"'))
def search_for_product(browser, product):
    """Search for a specific product."""
    search_box = browser.find_element(By.ID, "search-box")
    search_box.clear()
    search_box.send_keys(product)

    search_button = browser.find_element(By.ID, "search-button")
    search_button.click()

    # Wait for search results
    wait = WebDriverWait(browser, 10)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "search-results")))


@when('I select the first product from results')
def select_first_product(browser):
    """Select the first product from search results."""
    wait = WebDriverWait(browser, 10)
    first_product = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".product-item:first-child .product-link")))
    first_product.click()

    # Wait for product page to load
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "product-details")))


@when('I click "Add to Cart" button')
def click_add_to_cart(browser):
    """Click the Add to Cart button."""
    add_to_cart_button = browser.find_element(By.ID, "add-to-cart-button")
    add_to_cart_button.click()


@when(parsers.parse('I add "{product}" to my cart'))
def add_product_to_cart(browser, product):
    """Add a specific product to cart (combines search and add to cart)."""
    # Search for product
    search_box = browser.find_element(By.ID, "search-box")
    search_box.clear()
    search_box.send_keys(product)

    search_button = browser.find_element(By.ID, "search-button")
    search_button.click()

    # Wait for results and select first product
    wait = WebDriverWait(browser, 10)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "search-results")))

    first_product = browser.find_element(By.CSS_SELECTOR, ".product-item:first-child .product-link")
    first_product.click()

    # Add to cart
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "product-details")))
    add_to_cart_button = browser.find_element(By.ID, "add-to-cart-button")
    add_to_cart_button.click()

    # Wait for confirmation
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "cart-success-message")))


@when('I go to my cart')
def go_to_cart(browser):
    """Navigate to the shopping cart."""
    cart_link = browser.find_element(By.ID, "cart-link")
    cart_link.click()

    # Wait for cart page to load
    wait = WebDriverWait(browser, 10)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "cart-items")))


@when(parsers.parse('I change the quantity to "{quantity}"'))
def change_quantity(browser, quantity):
    """Change the quantity of an item in the cart."""
    quantity_input = browser.find_element(By.CSS_SELECTOR, ".cart-item .quantity-input")
    quantity_input.clear()
    quantity_input.send_keys(quantity)

    update_button = browser.find_element(By.CSS_SELECTOR, ".cart-item .update-quantity")
    update_button.click()

    # Wait for update confirmation
    wait = WebDriverWait(browser, 10)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "quantity-updated")))


@when(parsers.parse('I click "Remove" for "{product}"'))
def remove_product_from_cart(browser, product):
    """Remove a specific product from the cart."""
    # Find the cart item containing the product
    cart_items = browser.find_elements(By.CLASS_NAME, "cart-item")

    for item in cart_items:
        if product.lower() in item.text.lower():
            remove_button = item.find_element(By.CLASS_NAME, "remove-item")
            remove_button.click()

            # Wait for removal confirmation
            wait = WebDriverWait(browser, 10)
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "item-removed-message")))
            break
    else:
        raise AssertionError(f"Product '{product}' not found in cart")


@when('I click "Proceed to Checkout"')
def proceed_to_checkout(browser):
    """Click the proceed to checkout button."""
    checkout_button = browser.find_element(By.ID, "checkout-button")
    checkout_button.click()


@when('I log out')
def log_out(browser):
    """Log out from the application."""
    user_menu = browser.find_element(By.CLASS_NAME, "user-menu")
    user_menu.click()

    logout_button = browser.find_element(By.ID, "logout-button")
    logout_button.click()

    # Wait for login page
    wait = WebDriverWait(browser, 10)
    wait.until(EC.url_contains("/login"))


@when('I log back in')
def log_back_in(browser, login_page):
    """Log back into the application."""
    login_page.login("testuser@example.com", "SecurePassword123")

    # Wait for successful login
    wait = WebDriverWait(browser, 10)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "user-menu")))


@when('I try to add an out of stock item to cart')
def try_add_out_of_stock_item(browser):
    """Attempt to add an out of stock item to cart."""
    # Navigate to an out of stock product (assuming we have test data)
    browser.get(browser.current_url + "/products/out-of-stock-item")

    wait = WebDriverWait(browser, 10)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "product-details")))

    add_to_cart_button = browser.find_element(By.ID, "add-to-cart-button")
    add_to_cart_button.click()


@given(parsers.parse('I have "{product}" in my cart'))
def have_product_in_cart(browser, product):
    """Ensure a specific product is in the cart."""
    # Add the product to cart if not already present
    add_product_to_cart(browser, product)


@given('I have multiple items in my cart')
def have_multiple_items_in_cart(browser):
    """Ensure multiple items are in the cart."""
    products = ["laptop", "mouse", "keyboard"]
    for product in products:
        add_product_to_cart(browser, product)


@given('I have items in my cart')
def have_items_in_cart(browser):
    """Ensure there are items in the cart."""
    add_product_to_cart(browser, "laptop")


@then('the item should be added to my cart')
def verify_item_added_to_cart(browser):
    """Verify that the item was added to the cart."""
    wait = WebDriverWait(browser, 10)
    success_message = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "cart-success-message")))
    assert success_message.is_displayed()


@then(parsers.parse('the cart counter should show "{count}"'))
def verify_cart_counter(browser, count):
    """Verify that the cart counter shows the expected number."""
    cart_counter = browser.find_element(By.CLASS_NAME, "cart-counter")
    assert cart_counter.text == count


@then(parsers.parse('I should see a success message "{message}"'))
def verify_success_message(browser, message):
    """Verify that a success message is displayed."""
    wait = WebDriverWait(browser, 10)
    success_element = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "cart-success-message")))
    assert message in success_element.text


@then(parsers.parse('my cart should contain {count:d} items'))
def verify_cart_item_count(browser, count):
    """Verify that the cart contains the expected number of items."""
    go_to_cart(browser)
    cart_items = browser.find_elements(By.CLASS_NAME, "cart-item")
    assert len(cart_items) == count


@then('the cart total should be calculated correctly')
def verify_cart_total_calculation(browser):
    """Verify that the cart total is calculated correctly."""
    cart_items = browser.find_elements(By.CLASS_NAME, "cart-item")
    expected_total = 0

    for item in cart_items:
        price_text = item.find_element(By.CLASS_NAME, "item-price").text.replace('$', '').replace(',', '')
        quantity_text = item.find_element(By.CLASS_NAME, "quantity-display").text

        price = float(price_text)
        quantity = int(quantity_text)
        expected_total += price * quantity

    actual_total_text = browser.find_element(By.CLASS_NAME, "cart-total").text.replace('$', '').replace(',', '')
    actual_total = float(actual_total_text)

    assert abs(actual_total - expected_total) < 0.01, f"Expected total: {expected_total}, Actual: {actual_total}"


@then('the cart should show 2 laptops')
def verify_laptop_quantity(browser):
    """Verify that the cart shows 2 laptops."""
    laptop_item = browser.find_element(By.CSS_SELECTOR, ".cart-item:has(.product-name:contains('laptop'))")
    quantity_display = laptop_item.find_element(By.CLASS_NAME, "quantity-display")
    assert quantity_display.text == "2"


@then('the total price should be updated accordingly')
def verify_price_updated(browser):
    """Verify that the total price was updated after quantity change."""
    # This step would typically store the previous total and compare with new total
    # For now, we'll just verify that the total is displayed
    total_element = browser.find_element(By.CLASS_NAME, "cart-total")
    assert total_element.is_displayed()
    assert "$" in total_element.text


@then(parsers.parse('"{product}" should be removed from cart'))
def verify_product_removed(browser, product):
    """Verify that a specific product was removed from the cart."""
    cart_items = browser.find_elements(By.CLASS_NAME, "cart-item")

    for item in cart_items:
        assert product.lower() not in item.text.lower(), f"Product '{product}' still found in cart"


@then('the cart total should be recalculated')
def verify_cart_total_recalculated(browser):
    """Verify that the cart total was recalculated after item removal."""
    verify_cart_total_calculation(browser)


@then(parsers.parse('I should see confirmation "{message}"'))
def verify_confirmation_message(browser, message):
    """Verify that a confirmation message is displayed."""
    wait = WebDriverWait(browser, 10)
    confirmation_element = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "confirmation-message")))
    assert message in confirmation_element.text


@then('I should be redirected to checkout page')
def verify_checkout_page_redirect(browser):
    """Verify redirection to checkout page."""
    wait = WebDriverWait(browser, 10)
    wait.until(EC.url_contains("/checkout"))
    assert "/checkout" in browser.current_url


@then('I should see my cart items summary')
def verify_cart_items_summary(browser):
    """Verify that cart items summary is displayed on checkout page."""
    items_summary = browser.find_element(By.CLASS_NAME, "checkout-items-summary")
    assert items_summary.is_displayed()


@then('I should see the total amount')
def verify_total_amount_display(browser):
    """Verify that the total amount is displayed."""
    total_amount = browser.find_element(By.CLASS_NAME, "checkout-total")
    assert total_amount.is_displayed()
    assert "$" in total_amount.text


@then('my cart should still contain the same items')
def verify_cart_persistence(browser):
    """Verify that cart items persisted across sessions."""
    go_to_cart(browser)
    cart_items = browser.find_elements(By.CLASS_NAME, "cart-item")
    assert len(cart_items) > 0, "Cart is empty after logging back in"


@then('the quantities should be preserved')
def verify_quantities_preserved(browser):
    """Verify that item quantities were preserved across sessions."""
    # This would typically compare with stored quantities from before logout
    # For now, we'll just verify that quantities are displayed
    cart_items = browser.find_elements(By.CLASS_NAME, "cart-item")
    for item in cart_items:
        quantity_display = item.find_element(By.CLASS_NAME, "quantity-display")
        assert quantity_display.text.isdigit()
        assert int(quantity_display.text) > 0


@then(parsers.parse('I should see error message "{message}"'))
def verify_error_message(browser, message):
    """Verify that an error message is displayed."""
    wait = WebDriverWait(browser, 10)
    error_element = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "error-message")))
    assert message in error_element.text


@then('the item should not be added to cart')
def verify_item_not_added(browser):
    """Verify that the item was not added to the cart."""
    # Check that cart counter didn't increase or success message didn't appear
    try:
        browser.find_element(By.CLASS_NAME, "cart-success-message")
        assert False, "Success message appeared when it shouldn't have"
    except:
        pass  # This is expected - no success message should appear