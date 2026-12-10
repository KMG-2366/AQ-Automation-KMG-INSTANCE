Feature: Underwriting Questions

  Scenario: Select Underwriting Questions answers from Excel
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to Underwriting Questions
    And I select all Underwriting Questions answers from Excel
    Then all Underwriting Questions answers should match Excel
    And I cancel the current quote
