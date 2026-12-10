Feature: Crime

  Scenario: Save all Crime records from Excel in one quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to Applicant Information
    And I enter Applicant Information from Excel
    And I navigate to Locations
    And I save all Locations from Excel in the current quote
    Then all Locations should match the Excel records
    When I navigate to Crime
    And I save all Crime records from Excel in the current quote
    Then all Crime records should match the Excel records
