Feature: Contact Information

  Scenario: Enter Contact Information and process Premises from Excel
    Given I am logged into Agency AQ
    When I create a new quote
    And I complete Applicant Information from Excel
    And I save all Locations from Excel
    And I navigate to Contact Information
    And I enter Contact Information from Excel
    Then the Contact Information should match Excel data
    And the Premises result should match Excel on Contact Information
