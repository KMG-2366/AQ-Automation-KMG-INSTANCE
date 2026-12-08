Feature: General Liability Information

  Scenario: Enter all General Liability Information records from Excel in one quote
    Given General Liability Information records are loaded from Excel
    And I am logged into Agency AQ
    When I create a new quote
    And I navigate to General Liability Information
    And I enter all General Liability Information records from Excel
    Then all General Liability Information answers and records should match Excel
