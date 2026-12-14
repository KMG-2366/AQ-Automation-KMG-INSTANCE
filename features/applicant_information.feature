Feature: Applicant Information

  Scenario: Enter Applicant Information from Excel
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to Applicant Information
    And I enter Applicant Information from Excel
    Then the Applicant Information should match Excel data
    And I cancel the current quote
