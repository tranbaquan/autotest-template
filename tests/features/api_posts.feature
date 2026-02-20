@api @regression
Feature: Posts API Testing
  As a developer
  I want to test the Posts API endpoints
  So that I can ensure the API functions correctly

  Background:
    Given the API base URL is "https://jsonplaceholder.typicode.com"

  @positive @smoke
  Scenario: Get all posts
    When I send a GET request to "/posts"
    Then the response status code should be 200
    And the response should be a JSON array
    And the response should contain exactly 100 posts
    And each post should have the following fields:
      | field  | type    |
      | userId | integer |
      | id     | integer |
      | title  | string  |
      | body   | string  |

  @positive
  Scenario: Get a specific post by ID
    When I send a GET request to "/posts/1"
    Then the response status code should be 200
    And the response should be a JSON object
    And the response should contain:
      | field  | value |
      | userId | 1     |
      | id     | 1     |
    And the response should have field "title" with value containing text
    And the response should have field "body" with value containing text

  @positive
  Scenario: Get posts by user ID
    When I send a GET request to "/posts" with parameter "userId" as "1"
    Then the response status code should be 200
    And the response should be a JSON array
    And the response should contain at least 1 post
    And all posts should have userId equal to 1

  @negative
  Scenario: Get non-existent post
    When I send a GET request to "/posts/999"
    Then the response status code should be 404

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
    And the response should contain:
      | field  | value                    |
      | title  | Test Post Title          |
      | body   | This is a test post body |
      | userId | 1                        |
    And the response should have field "id" with integer value

  @positive @crud
  Scenario: Update an existing post
    Given I have updated post data:
      | field  | value                        |
      | id     | 1                            |
      | title  | Updated Test Post Title      |
      | body   | This is an updated post body |
      | userId | 1                            |
    When I send a PUT request to "/posts/1" with the updated data
    Then the response status code should be 200
    And the response should be a JSON object
    And the response should contain:
      | field  | value                        |
      | id     | 1                            |
      | title  | Updated Test Post Title      |
      | body   | This is an updated post body |
      | userId | 1                            |

  @positive @crud
  Scenario: Partially update a post
    Given I have partial post data:
      | field | value                 |
      | title | Partially Updated Title |
    When I send a PATCH request to "/posts/1" with the partial data
    Then the response status code should be 200
    And the response should be a JSON object
    And the response should contain:
      | field | value                 |
      | title | Partially Updated Title |
    And the response should have field "id" with value 1
    And the response should have field "userId" with value 1

  @positive @crud
  Scenario: Delete a post
    When I send a DELETE request to "/posts/1"
    Then the response status code should be 200

  @validation
  Scenario Outline: Validate post data for different posts
    When I send a GET request to "/posts/<postId>"
    Then the response status code should be 200
    And the response should have integer field "userId" with value greater than 0
    And the response should have integer field "id" with value <postId>
    And the response should have string field "title" that is not empty
    And the response should have string field "body" that is not empty

    Examples:
      | postId |
      | 1      |
      | 2      |
      | 5      |
      | 10     |
      | 50     |