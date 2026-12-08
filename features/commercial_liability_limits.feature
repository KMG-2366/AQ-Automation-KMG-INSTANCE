Feature: Commercial Liability Limits

  Scenario: Enter Commercial Liability Limits from Excel
    Given I am logged into Agency AQ
    When I create a new quote
    And I complete Applicant Information from Excel
    And I save all Locations from Excel
    And I navigate to Contact Information
    And I enter Contact Information from Excel
    Then the Contact Information should match Excel data
    And the Premises result should match Excel on Contact Information
    When I navigate to Commercial Liability Limits
    And I enter Commercial Liability Limits from Excel
    Then the Commercial Liability Limits should match Excel data

    When I save Schedule of Hazards after Locations from Excel
    Then all Schedule of Hazards records should be saved from Excel
    When I enter the remaining Commercial Liability fields from Excel
    Then the remaining Commercial Liability fields should match Excel data
