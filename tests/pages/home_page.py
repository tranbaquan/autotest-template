"""Home page object containing home page functionality."""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from tests.pages.base_page import BasePage


class HomePage(BasePage):
    """Home page object for handling home page interactions."""

    # Locators
    SEARCH_BOX = (By.ID, "search-box")
    SEARCH_BUTTON = (By.ID, "search-button")
    SEARCH_SUGGESTIONS_DROPDOWN = (By.CLASS_NAME, "search-suggestions-dropdown")
    SUGGESTION_ITEMS = (By.CLASS_NAME, "suggestion-item")
    CART_LINK = (By.ID, "cart-link")
    CART_COUNTER = (By.CLASS_NAME, "cart-counter")
    USER_MENU = (By.CLASS_NAME, "user-menu")
    LOGOUT_BUTTON = (By.ID, "logout-button")
    NAVIGATION_MENU = (By.CLASS_NAME, "nav-menu")
    FEATURED_PRODUCTS = (By.CLASS_NAME, "featured-products")
    CATEGORIES_SECTION = (By.CLASS_NAME, "categories-section")
    HERO_BANNER = (By.CLASS_NAME, "hero-banner")

    def __init__(self, driver):
        """Initialize the home page."""
        super().__init__(driver)
        self.url_path = "/"

    def navigate_to_home_page(self, base_url):
        """Navigate to the home page."""
        home_url = f"{base_url}{self.url_path}"
        self.driver.get(home_url)
        self.wait_for_page_load()
        self.logger.info(f"Navigated to home page: {home_url}")

    def wait_for_page_load(self):
        """Wait for the home page to load completely."""
        self.wait_for_visible(self.SEARCH_BOX)
        self.logger.info("Home page loaded successfully")

    def enter_search_term(self, search_term):
        """Enter a search term in the search box."""
        self.enter_text(self.SEARCH_BOX, search_term)

    def click_search_button(self):
        """Click the search button."""
        self.click_element(self.SEARCH_BUTTON)

    def search_for_product(self, product_name):
        """Perform a complete search operation."""
        self.enter_search_term(product_name)
        self.click_search_button()
        self.logger.info(f"Searched for product: {product_name}")

    def search_with_enter_key(self, product_name):
        """Search by typing and pressing Enter key."""
        search_box = self.find_element(self.SEARCH_BOX)
        search_box.clear()
        search_box.send_keys(product_name)
        search_box.send_keys(Keys.ENTER)
        self.logger.info(f"Searched for product using Enter key: {product_name}")

    def start_typing_search_term(self, partial_term):
        """Start typing to trigger autocomplete suggestions."""
        search_box = self.find_element(self.SEARCH_BOX)
        search_box.clear()

        # Type character by character to trigger autocomplete
        for char in partial_term:
            search_box.send_keys(char)
            # Small delay to simulate real typing and trigger autocomplete
            self.driver.implicitly_wait(0.5)

        self.logger.info(f"Started typing: {partial_term}")

    def wait_for_search_suggestions(self):
        """Wait for search suggestions dropdown to appear."""
        self.wait_for_visible(self.SEARCH_SUGGESTIONS_DROPDOWN)
        self.logger.info("Search suggestions dropdown appeared")

    def get_search_suggestions(self):
        """Get all search suggestion items."""
        self.wait_for_search_suggestions()
        suggestions = self.find_elements(self.SUGGESTION_ITEMS)
        suggestion_texts = [suggestion.text for suggestion in suggestions]
        self.logger.info(f"Found search suggestions: {suggestion_texts}")
        return suggestion_texts

    def select_suggestion(self, suggestion_text):
        """Select a specific suggestion from the dropdown."""
        suggestions = self.find_elements(self.SUGGESTION_ITEMS)
        for suggestion in suggestions:
            if suggestion_text in suggestion.text:
                suggestion.click()
                self.logger.info(f"Selected suggestion: {suggestion_text}")
                return
        raise ValueError(f"Suggestion '{suggestion_text}' not found")

    def clear_search_box(self):
        """Clear the search box."""
        search_box = self.find_element(self.SEARCH_BOX)
        search_box.clear()

    def get_search_box_value(self):
        """Get the current value in the search box."""
        return self.get_attribute(self.SEARCH_BOX, "value")

    def click_cart_icon(self):
        """Click on the shopping cart icon."""
        self.click_element(self.CART_LINK)
        self.logger.info("Clicked cart icon")

    def get_cart_counter_value(self):
        """Get the cart counter value."""
        try:
            return self.get_text(self.CART_COUNTER)
        except:
            return "0"  # Default to 0 if counter is not visible

    def is_user_logged_in(self):
        """Check if user is logged in by looking for user menu."""
        return self.is_element_visible(self.USER_MENU)

    def click_user_menu(self):
        """Click on the user menu."""
        self.click_element(self.USER_MENU)

    def logout(self):
        """Perform logout operation."""
        self.click_user_menu()
        self.click_element(self.LOGOUT_BUTTON)
        self.logger.info("User logged out")

    def get_featured_products(self):
        """Get all featured product elements."""
        return self.find_elements(self.FEATURED_PRODUCTS)

    def click_featured_product(self, index=0):
        """Click on a featured product by index."""
        featured_products = self.get_featured_products()
        if index < len(featured_products):
            featured_products[index].click()
            self.logger.info(f"Clicked featured product at index: {index}")
        else:
            raise IndexError(f"Featured product index {index} out of range")

    def navigate_to_category(self, category_name):
        """Navigate to a specific product category."""
        categories_section = self.find_element(self.CATEGORIES_SECTION)
        category_link = categories_section.find_element(By.XPATH, f"//a[contains(text(), '{category_name}')]")
        category_link.click()
        self.logger.info(f"Navigated to category: {category_name}")

    def is_hero_banner_visible(self):
        """Check if the hero banner is visible."""
        return self.is_element_visible(self.HERO_BANNER)

    def get_hero_banner_text(self):
        """Get text from the hero banner."""
        return self.get_text(self.HERO_BANNER)

    def is_on_home_page(self):
        """Verify that we are currently on the home page."""
        return (self.get_current_url().endswith("/") or
                self.get_current_url().endswith("/home")) and \
               self.is_element_visible(self.SEARCH_BOX)