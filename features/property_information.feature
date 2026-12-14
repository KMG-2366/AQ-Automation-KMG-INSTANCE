Feature: Property Information

  Scenario: Save all Property Information records from Excel in one quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I enter Applicant Information from Excel
    And I navigate to Property Information
    And I save all Property Information records from Excel in the current quote
    Then all Property Information records should match the Excel records
    And I cancel the current quote
