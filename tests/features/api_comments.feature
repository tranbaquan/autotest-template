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
    And all comments should have postId equal to 1

  @positive
  Scenario: Get a specific comment by ID
    When I send a GET request to "/comments/1"
    Then the response status code should be 200
    And the response should be a JSON object
    And the response should contain:
      | field  | value |
      | postId | 1     |
      | id     | 1     |
    And the response should have field "name" with value containing text
    And the response should have field "email" with a valid email format
    And the response should have field "body" with value containing text

  @positive
  Scenario: Get all comments
    When I send a GET request to "/comments"
    Then the response status code should be 200
    And the response should be a JSON array
    And the response should contain at least 500 comments
    And each comment should have all required fields

  @negative
  Scenario: Get comments for non-existent post
    When I send a GET request to "/comments" with parameter "postId" as "99999"
    Then the response status code should be 200
    And the response should be a JSON array
    And the response should be empty

  @negative
  Scenario: Get non-existent comment by ID
    When I send a GET request to "/comments/99999"
    Then the response status code should be 404

  @positive
  Scenario Outline: Get comments for different post IDs
    When I send a GET request to "/comments" with parameter "postId" as "<postId>"
    Then the response status code should be 200
    And the response should be a JSON array
    And all comments should have postId equal to <postId>

    Examples:
      | postId |
      | 1      |
      | 2      |
      | 3      |
      | 5      |
      | 10     |

  @performance
  Scenario: API response time should be acceptable
    When I send a GET request to "/comments?postId=1"
    Then the response status code should be 200
    And the response time should be less than 2000 milliseconds

  @validation
  Scenario: Validate comment data structure and types
    When I send a GET request to "/comments/1"
    Then the response status code should be 200
    And the response should have integer field "postId" with value greater than 0
    And the response should have integer field "id" with value greater than 0
    And the response should have string field "name" that is not empty
    And the response should have string field "email" that matches email pattern
    And the response should have string field "body" that is not empty