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

  @negative
  Scenario Outline: Login validation for empty fields
    When I enter username "<username>"
    And I enter password "<password>"
    And I click the login button
    Then I should see validation error "<error_message>"

    Examples:
      | username           | password        | error_message                    |
      |                    | SecurePassword  | Username is required             |
      | testuser@example.com |               | Password is required             |
      |                    |                 | Username and Password required   |

  @security
  Scenario: Account lockout after multiple failed attempts
    When I attempt to login with invalid credentials 5 times
    Then the account should be locked
    And I should see error message "Account locked due to multiple failed attempts"