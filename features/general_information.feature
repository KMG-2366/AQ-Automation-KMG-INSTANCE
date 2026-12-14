Feature: General Information

  Scenario: Select General Information answers from Excel
    Given I am logged into Agency AQ
    When I create a new quote
    And I complete Applicant Information from Excel
    And I navigate to General Information
    And I select all General Information answers from Excel
    Then all General Information answers should match Excel
    And I cancel the current quote
