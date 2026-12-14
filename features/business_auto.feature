Feature: Business Auto

  Scenario: Enter Business Auto details from Excel
    Given I am logged into Agency AQ
    When I create a new quote
    And I complete Applicant Information from Excel
    And I save all Locations from Excel
    And I navigate to Contact Information
    And I enter Contact Information from Excel
    Then the Contact Information should match Excel data
    And the Premises result should match Excel on Contact Information
    When I navigate to Business Auto
    And I enter Business Auto details from Excel
    Then all Business Auto records should match Excel data
