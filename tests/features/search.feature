@regression @ui
Feature: Product Search
  As a customer
  I want to search for products
  So that I can find items I want to purchase

  Background:
    Given I am on the home page
    And I am logged in as a customer

  @positive
  Scenario: Search for existing product
    When I enter "laptop" in the search box
    And I click the search button
    Then I should see search results containing "laptop"
    And the results should be displayed in a grid format
    And each result should contain product name, price, and image

  @positive
  Scenario: Search with filters
    When I enter "smartphone" in the search box
    And I click the search button
    And I apply price filter "100-500"
    And I apply brand filter "Samsung"
    Then I should see filtered results for Samsung smartphones
    And all displayed prices should be between 100 and 500

  @negative
  Scenario: Search for non-existing product
    When I enter "nonexistentproduct12345" in the search box
    And I click the search button
    Then I should see message "No products found"
    And I should see suggested alternatives

  @positive
  Scenario: Search suggestions and autocomplete
    When I start typing "lap" in the search box
    Then I should see search suggestions dropdown
    And suggestions should include "laptop", "laptop bag", "laptop stand"
    When I select "laptop" from suggestions
    Then the search should be executed automatically

  @edge-case
  Scenario: Search with special characters
    When I enter "C++ programming" in the search box
    And I click the search button
    Then I should see relevant programming books
    And the search term should be handled correctly