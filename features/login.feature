Feature: User Login
  As a registered user
  I want to log in to the application
  So that I can see the inventory

  Scenario Outline: Login attempts
    Given I open the Swag Labs login page
    When I enter username "<user>" and password "<pwd>"
    And I click the login button
    Then I should see the result "<result>"

    Examples:
      | user            | pwd          | result       |
      | standard_user   | secret_sauce | Products     |
      | standard_user   | wrong        | do not match |
      | locked_out_user | secret_sauce | locked out   |
