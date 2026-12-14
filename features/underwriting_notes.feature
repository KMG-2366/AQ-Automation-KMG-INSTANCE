Feature: Underwriting Notes

  Scenario: Open Underwriting Notes in a new quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to Underwriting Notes
    Then the Underwriting Notes page should be displayed
