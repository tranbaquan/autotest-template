"""Shopping cart page object containing cart-specific functionality."""

from selenium.webdriver.common.by import By
from tests.pages.base_page import BasePage
import re


class ShoppingCartPage(BasePage):
    """Shopping cart page object for handling cart interactions."""

    # Locators
    CART_ITEMS_CONTAINER = (By.CLASS_NAME, "cart-items")
    CART_ITEM = (By.CLASS_NAME, "cart-item")
    CART_EMPTY_MESSAGE = (By.CLASS_NAME, "cart-empty-message")
    CART_TOTAL = (By.CLASS_NAME, "cart-total")
    CART_SUBTOTAL = (By.CLASS_NAME, "cart-subtotal")
    CART_TAX = (By.CLASS_NAME, "cart-tax")
    CART_SHIPPING = (By.CLASS_NAME, "cart-shipping")
    CHECKOUT_BUTTON = (By.ID, "checkout-button")
    CONTINUE_SHOPPING_BUTTON = (By.ID, "continue-shopping-button")
    CART_ITEM_NAME = (By.CLASS_NAME, "cart-item-name")
    CART_ITEM_PRICE = (By.CLASS_NAME, "item-price")
    CART_ITEM_QUANTITY = (By.CLASS_NAME, "quantity-input")
    QUANTITY_UPDATE_BUTTON = (By.CLASS_NAME, "update-quantity")
    QUANTITY_DISPLAY = (By.CLASS_NAME, "quantity-display")
    REMOVE_ITEM_BUTTON = (By.CLASS_NAME, "remove-item")
    ITEM_REMOVED_MESSAGE = (By.CLASS_NAME, "item-removed-message")
    QUANTITY_UPDATED_MESSAGE = (By.CLASS_NAME, "quantity-updated")
    CART_COUNTER = (By.CLASS_NAME, "cart-counter")
    DISCOUNT_CODE_INPUT = (By.ID, "discount-code")
    APPLY_DISCOUNT_BUTTON = (By.ID, "apply-discount")
    DISCOUNT_MESSAGE = (By.CLASS_NAME, "discount-message")

    def __init__(self, driver):
        """Initialize the shopping cart page."""
        super().__init__(driver)
        self.url_path = "/cart"

    def navigate_to_cart(self, base_url):
        """Navigate to the shopping cart page."""
        cart_url = f"{base_url}{self.url_path}"
        self.driver.get(cart_url)
        self.wait_for_page_load()
        self.logger.info(f"Navigated to cart page: {cart_url}")

    def wait_for_page_load(self):
        """Wait for the cart page to load completely."""
        # Wait for either cart items or empty cart message
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import TimeoutException

        try:
            self.wait_for_visible(self.CART_ITEMS_CONTAINER, timeout=5)
        except TimeoutException:
            self.wait_for_visible(self.CART_EMPTY_MESSAGE, timeout=5)

        self.logger.info("Cart page loaded successfully")

    def get_cart_items(self):
        """Get all cart item elements."""
        try:
            return self.find_elements(self.CART_ITEM)
        except:
            return []

    def get_cart_items_count(self):
        """Get the number of items in the cart."""
        cart_items = self.get_cart_items()
        return len(cart_items)

    def is_cart_empty(self):
        """Check if the cart is empty."""
        return self.is_element_visible(self.CART_EMPTY_MESSAGE)

    def get_empty_cart_message(self):
        """Get the empty cart message text."""
        return self.get_text(self.CART_EMPTY_MESSAGE)

    def get_cart_total(self):
        """Get the cart total amount as a float."""
        total_text = self.get_text(self.CART_TOTAL)
        # Extract numeric value from total string
        total_match = re.search(r'[\d,]+\.?\d*', total_text.replace('$', '').replace(',', ''))
        return float(total_match.group()) if total_match else 0.0

    def get_cart_subtotal(self):
        """Get the cart subtotal amount as a float."""
        try:
            subtotal_text = self.get_text(self.CART_SUBTOTAL)
            subtotal_match = re.search(r'[\d,]+\.?\d*', subtotal_text.replace('$', '').replace(',', ''))
            return float(subtotal_match.group()) if subtotal_match else 0.0
        except:
            return 0.0

    def get_cart_tax(self):
        """Get the cart tax amount as a float."""
        try:
            tax_text = self.get_text(self.CART_TAX)
            tax_match = re.search(r'[\d,]+\.?\d*', tax_text.replace('$', '').replace(',', ''))
            return float(tax_match.group()) if tax_match else 0.0
        except:
            return 0.0

    def get_cart_shipping(self):
        """Get the cart shipping amount as a float."""
        try:
            shipping_text = self.get_text(self.CART_SHIPPING)
            shipping_match = re.search(r'[\d,]+\.?\d*', shipping_text.replace('$', '').replace(',', ''))
            return float(shipping_match.group()) if shipping_match else 0.0
        except:
            return 0.0

    def click_checkout_button(self):
        """Click the checkout button."""
        self.click_element(self.CHECKOUT_BUTTON)
        self.logger.info("Clicked checkout button")

    def click_continue_shopping(self):
        """Click the continue shopping button."""
        self.click_element(self.CONTINUE_SHOPPING_BUTTON)
        self.logger.info("Clicked continue shopping button")

    def get_item_by_name(self, product_name):
        """Get a cart item element by product name."""
        cart_items = self.get_cart_items()
        for item in cart_items:
            try:
                item_name = item.find_element(*self.CART_ITEM_NAME).text
                if product_name.lower() in item_name.lower():
                    return item
            except:
                continue
        return None

    def get_item_name(self, cart_item):
        """Get the name of a cart item."""
        return cart_item.find_element(*self.CART_ITEM_NAME).text

    def get_item_price(self, cart_item):
        """Get the price of a cart item as a float."""
        price_text = cart_item.find_element(*self.CART_ITEM_PRICE).text
        price_match = re.search(r'[\d,]+\.?\d*', price_text.replace('$', '').replace(',', ''))
        return float(price_match.group()) if price_match else 0.0

    def get_item_quantity(self, cart_item):
        """Get the quantity of a cart item."""
        try:
            # Try to get from input field first
            quantity_input = cart_item.find_element(*self.CART_ITEM_QUANTITY)
            return int(quantity_input.get_attribute("value"))
        except:
            # Fallback to display element
            quantity_display = cart_item.find_element(*self.QUANTITY_DISPLAY)
            return int(quantity_display.text)

    def update_item_quantity(self, product_name, new_quantity):
        """Update the quantity of a specific item in the cart."""
        cart_item = self.get_item_by_name(product_name)
        if cart_item:
            quantity_input = cart_item.find_element(*self.CART_ITEM_QUANTITY)
            quantity_input.clear()
            quantity_input.send_keys(str(new_quantity))

            update_button = cart_item.find_element(*self.QUANTITY_UPDATE_BUTTON)
            update_button.click()

            self.wait_for_quantity_update()
            self.logger.info(f"Updated quantity for {product_name} to {new_quantity}")
        else:
            raise ValueError(f"Product '{product_name}' not found in cart")

    def remove_item(self, product_name):
        """Remove a specific item from the cart."""
        cart_item = self.get_item_by_name(product_name)
        if cart_item:
            remove_button = cart_item.find_element(*self.REMOVE_ITEM_BUTTON)
            remove_button.click()

            self.wait_for_item_removal()
            self.logger.info(f"Removed {product_name} from cart")
        else:
            raise ValueError(f"Product '{product_name}' not found in cart")

    def wait_for_quantity_update(self):
        """Wait for quantity update confirmation."""
        self.wait_for_visible(self.QUANTITY_UPDATED_MESSAGE)
        self.logger.info("Quantity update confirmed")

    def wait_for_item_removal(self):
        """Wait for item removal confirmation."""
        self.wait_for_visible(self.ITEM_REMOVED_MESSAGE)
        self.logger.info("Item removal confirmed")

    def get_item_removal_message(self):
        """Get the item removal confirmation message."""
        return self.get_text(self.ITEM_REMOVED_MESSAGE)

    def calculate_expected_total(self):
        """Calculate the expected total based on individual item prices and quantities."""
        cart_items = self.get_cart_items()
        total = 0.0

        for item in cart_items:
            price = self.get_item_price(item)
            quantity = self.get_item_quantity(item)
            total += price * quantity

        # Add tax and shipping if present
        total += self.get_cart_tax()
        total += self.get_cart_shipping()

        return total

    def verify_cart_total_calculation(self):
        """Verify that the cart total is calculated correctly."""
        expected_total = self.calculate_expected_total()
        actual_total = self.get_cart_total()

        # Allow for small floating point differences
        difference = abs(actual_total - expected_total)
        is_correct = difference < 0.01

        self.logger.info(f"Cart total verification - Expected: {expected_total}, Actual: {actual_total}, Correct: {is_correct}")
        return is_correct

    def apply_discount_code(self, discount_code):
        """Apply a discount code to the cart."""
        self.enter_text(self.DISCOUNT_CODE_INPUT, discount_code)
        self.click_element(self.APPLY_DISCOUNT_BUTTON)
        self.logger.info(f"Applied discount code: {discount_code}")

    def get_discount_message(self):
        """Get the discount application message."""
        return self.get_text(self.DISCOUNT_MESSAGE)

    def is_checkout_button_enabled(self):
        """Check if the checkout button is enabled."""
        checkout_button = self.find_element(self.CHECKOUT_BUTTON)
        return checkout_button.is_enabled()

    def get_all_item_names(self):
        """Get names of all items in the cart."""
        cart_items = self.get_cart_items()
        item_names = []
        for item in cart_items:
            try:
                name = self.get_item_name(item)
                item_names.append(name)
            except:
                continue
        return item_names

    def is_product_in_cart(self, product_name):
        """Check if a specific product is in the cart."""
        item_names = self.get_all_item_names()
        return any(product_name.lower() in name.lower() for name in item_names)

    def clear_cart(self):
        """Remove all items from the cart."""
        cart_items = self.get_cart_items()
        for item in cart_items:
            remove_button = item.find_element(*self.REMOVE_ITEM_BUTTON)
            remove_button.click()
            self.wait_for_item_removal()
        self.logger.info("Cleared all items from cart")

    def is_on_cart_page(self):
        """Verify that we are currently on the cart page."""
        return self.url_path in self.get_current_url()