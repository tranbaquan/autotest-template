@regression @ui
Feature: Shopping Cart
  As a customer
  I want to manage items in my shopping cart
  So that I can purchase the products I want

  Background:
    Given I am on the home page
    And I am logged in as a customer

  @positive
  Scenario: Add single item to cart
    When I search for "wireless headphones"
    And I select the first product from results
    And I click "Add to Cart" button
    Then the item should be added to my cart
    And the cart counter should show "1"
    And I should see a success message "Item added to cart"

  @positive
  Scenario: Add multiple items to cart
    When I add "laptop" to my cart
    And I add "mouse" to my cart
    And I add "keyboard" to my cart
    Then my cart should contain 3 items
    And the cart total should be calculated correctly

  @positive
  Scenario: Update item quantity in cart
    Given I have "laptop" in my cart
    When I go to my cart
    And I change the quantity to "2"
    Then the cart should show 2 laptops
    And the total price should be updated accordingly

  @positive
  Scenario: Remove item from cart
    Given I have multiple items in my cart
    When I go to my cart
    And I click "Remove" for "mouse"
    Then "mouse" should be removed from cart
    And the cart total should be recalculated
    And I should see confirmation "Item removed from cart"

  @positive
  Scenario: Proceed to checkout
    Given I have items in my cart
    When I go to my cart
    And I click "Proceed to Checkout"
    Then I should be redirected to checkout page
    And I should see my cart items summary
    And I should see the total amount

  @edge-case
  Scenario: Cart persistence across sessions
    Given I have items in my cart
    When I log out
    And I log back in
    Then my cart should still contain the same items
    And the quantities should be preserved

  @negative
  Scenario: Add out of stock item to cart
    When I try to add an out of stock item to cart
    Then I should see error message "Item is out of stock"
    And the item should not be added to cart