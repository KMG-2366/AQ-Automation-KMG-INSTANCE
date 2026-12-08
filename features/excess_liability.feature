Feature: Excess Liability

  Scenario: Save all Excess Liability records from Excel in one quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I enter Applicant Information from Excel
    And I navigate to Excess Liability
    And I save all Excess Liability records from Excel in the current quote
    Then all Excess Liability records should match the Excel records
    And I cancel the current quote
