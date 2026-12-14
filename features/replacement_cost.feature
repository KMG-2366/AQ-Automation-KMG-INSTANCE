Feature: Replacement Cost

  Scenario: Save all Replacement Cost records from Excel in one quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to Applicant Information
    And I enter Applicant Information from Excel
    And I navigate to Locations
    And I save the first Location from Excel for Replacement Cost
    Then the first Location for Replacement Cost should match Excel
    When I navigate to Replacement Cost
    And I save all Replacement Cost records from Excel in the current quote
    Then all Replacement Cost records should match the Excel records
