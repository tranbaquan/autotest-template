"""Product page object containing product-specific functionality."""

from selenium.webdriver.common.by import By
from tests.pages.base_page import BasePage


class ProductPage(BasePage):
    """Product page object for handling product page interactions."""

    # Locators
    PRODUCT_DETAILS = (By.CLASS_NAME, "product-details")
    PRODUCT_NAME = (By.CLASS_NAME, "product-name")
    PRODUCT_PRICE = (By.CLASS_NAME, "product-price")
    PRODUCT_IMAGE = (By.CLASS_NAME, "product-image")
    PRODUCT_DESCRIPTION = (By.CLASS_NAME, "product-description")
    ADD_TO_CART_BUTTON = (By.ID, "add-to-cart-button")
    QUANTITY_INPUT = (By.ID, "quantity-input")
    QUANTITY_INCREASE = (By.CLASS_NAME, "quantity-increase")
    QUANTITY_DECREASE = (By.CLASS_NAME, "quantity-decrease")
    ADD_TO_WISHLIST_BUTTON = (By.ID, "add-to-wishlist-button")
    PRODUCT_RATING = (By.CLASS_NAME, "product-rating")
    REVIEWS_SECTION = (By.CLASS_NAME, "reviews-section")
    REVIEW_ITEMS = (By.CLASS_NAME, "review-item")
    OUT_OF_STOCK_MESSAGE = (By.CLASS_NAME, "out-of-stock-message")
    SUCCESS_MESSAGE = (By.CLASS_NAME, "cart-success-message")
    PRODUCT_SPECIFICATIONS = (By.CLASS_NAME, "product-specifications")
    RELATED_PRODUCTS = (By.CLASS_NAME, "related-products")
    BREADCRUMB_NAVIGATION = (By.CLASS_NAME, "breadcrumb")

    def __init__(self, driver):
        """Initialize the product page."""
        super().__init__(driver)

    def wait_for_page_load(self):
        """Wait for the product page to load completely."""
        self.wait_for_visible(self.PRODUCT_DETAILS)
        self.logger.info("Product page loaded successfully")

    def get_product_name(self):
        """Get the product name."""
        return self.get_text(self.PRODUCT_NAME)

    def get_product_price(self):
        """Get the product price."""
        price_text = self.get_text(self.PRODUCT_PRICE)
        # Extract numeric value from price string
        import re
        price_match = re.search(r'[\d,]+\.?\d*', price_text.replace('$', '').replace(',', ''))
        return float(price_match.group()) if price_match else 0.0

    def get_product_description(self):
        """Get the product description."""
        return self.get_text(self.PRODUCT_DESCRIPTION)

    def click_add_to_cart(self):
        """Click the add to cart button."""
        self.click_element(self.ADD_TO_CART_BUTTON)
        self.logger.info("Clicked add to cart button")

    def add_to_cart_with_quantity(self, quantity=1):
        """Add product to cart with specified quantity."""
        self.set_quantity(quantity)
        self.click_add_to_cart()
        self.logger.info(f"Added product to cart with quantity: {quantity}")

    def set_quantity(self, quantity):
        """Set the quantity for the product."""
        quantity_input = self.find_element(self.QUANTITY_INPUT)
        quantity_input.clear()
        quantity_input.send_keys(str(quantity))
        self.logger.info(f"Set quantity to: {quantity}")

    def get_quantity(self):
        """Get the current quantity value."""
        return int(self.get_attribute(self.QUANTITY_INPUT, "value"))

    def increase_quantity(self):
        """Increase product quantity by one."""
        self.click_element(self.QUANTITY_INCREASE)
        self.logger.info("Increased quantity by 1")

    def decrease_quantity(self):
        """Decrease product quantity by one."""
        self.click_element(self.QUANTITY_DECREASE)
        self.logger.info("Decreased quantity by 1")

    def click_add_to_wishlist(self):
        """Click the add to wishlist button."""
        self.click_element(self.ADD_TO_WISHLIST_BUTTON)
        self.logger.info("Added product to wishlist")

    def get_product_rating(self):
        """Get the product rating."""
        try:
            rating_text = self.get_text(self.PRODUCT_RATING)
            import re
            rating_match = re.search(r'(\d+\.?\d*)', rating_text)
            return float(rating_match.group(1)) if rating_match else 0.0
        except:
            return 0.0

    def get_reviews_count(self):
        """Get the number of reviews for the product."""
        reviews = self.find_elements(self.REVIEW_ITEMS)
        return len(reviews)

    def get_first_review_text(self):
        """Get the text of the first review."""
        reviews = self.find_elements(self.REVIEW_ITEMS)
        if reviews:
            return reviews[0].text
        return None

    def is_product_out_of_stock(self):
        """Check if the product is out of stock."""
        return self.is_element_visible(self.OUT_OF_STOCK_MESSAGE)

    def is_add_to_cart_button_enabled(self):
        """Check if the add to cart button is enabled."""
        button = self.find_element(self.ADD_TO_CART_BUTTON)
        return button.is_enabled()

    def wait_for_add_to_cart_success(self):
        """Wait for the add to cart success message."""
        self.wait_for_visible(self.SUCCESS_MESSAGE)
        self.logger.info("Add to cart success message appeared")

    def get_success_message(self):
        """Get the success message text."""
        return self.get_text(self.SUCCESS_MESSAGE)

    def get_product_specifications(self):
        """Get product specifications as a dictionary."""
        specs_section = self.find_element(self.PRODUCT_SPECIFICATIONS)
        spec_items = specs_section.find_elements(By.CLASS_NAME, "spec-item")

        specifications = {}
        for item in spec_items:
            try:
                key_element = item.find_element(By.CLASS_NAME, "spec-key")
                value_element = item.find_element(By.CLASS_NAME, "spec-value")
                specifications[key_element.text] = value_element.text
            except:
                continue

        return specifications

    def get_related_products(self):
        """Get all related product elements."""
        related_section = self.find_element(self.RELATED_PRODUCTS)
        return related_section.find_elements(By.CLASS_NAME, "related-product-item")

    def click_related_product(self, index=0):
        """Click on a related product by index."""
        related_products = self.get_related_products()
        if index < len(related_products):
            related_products[index].click()
            self.logger.info(f"Clicked related product at index: {index}")
        else:
            raise IndexError(f"Related product index {index} out of range")

    def get_breadcrumb_path(self):
        """Get the breadcrumb navigation path."""
        breadcrumb = self.find_element(self.BREADCRUMB_NAVIGATION)
        breadcrumb_items = breadcrumb.find_elements(By.CLASS_NAME, "breadcrumb-item")
        return [item.text for item in breadcrumb_items]

    def click_product_image(self):
        """Click on the product image to view larger version."""
        self.click_element(self.PRODUCT_IMAGE)

    def get_product_image_src(self):
        """Get the source URL of the product image."""
        return self.get_attribute(self.PRODUCT_IMAGE, "src")

    def is_on_product_page(self):
        """Verify that we are currently on a product page."""
        return "/product" in self.get_current_url() and self.is_element_visible(self.PRODUCT_DETAILS)