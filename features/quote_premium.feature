Feature: Quote Premium

  Scenario: Quote Premium after the full quote flow
    Given General Liability Information records are loaded from Excel
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to Applicant Information
    And I enter Applicant Information from Excel
    Then the Applicant Information should match Excel data
    When I navigate to Locations
    And I save all Locations from Excel in the current quote
    Then all Locations should match the Excel records
    When I refresh Property Insight once for the saved Locations
    And I navigate to the Property Insight
    And I enter Property Insights data from Excel
    And I navigate to Contact Information
    And I enter Contact Information from Excel
    Then the Contact Information should match Excel data
    Then the Premises result should match Excel on Contact Information
    When I navigate to General Information
    And I select all General Information answers from Excel
    Then all General Information answers should match Excel
    When I navigate to Prior History
    And I save all Prior History records from Excel in the current quote
    Then all Prior History records should match the Excel records
    When I navigate to Commercial Liability Limits
    And I enter Commercial Liability Limits from Excel
    Then the Commercial Liability Limits should match Excel data
    When I save Schedule of Hazards after Locations from Excel
    Then all Schedule of Hazards records should be saved from Excel
    When I enter the remaining Commercial Liability fields from Excel
    Then the remaining Commercial Liability fields should match Excel data
    When I navigate to General Liability Information
    And I enter all General Liability Information records from Excel
    Then all General Liability Information answers and records should match Excel
    When I navigate to Property Information
    And I save all Property Information records from Excel in the current quote
    Then all Property Information records should match the Excel records
    When I navigate to Business Auto
    And I enter Business Auto details from Excel
    Then all Business Auto records should match Excel data
    When I navigate to Crime
    And I save all Crime records from Excel in the current quote
    Then all Crime records should match the Excel records
    When I navigate to Excess Liability
    And I save all Excess Liability records from Excel in the current quote
    Then all Excess Liability records should match the Excel records
    When I navigate to Inland Marine
    And I enter Inland Marine details from Excel
    Then all Inland Marine records should match Excel data
    When I navigate to Replacement Cost
    And I save all Replacement Cost records from Excel in the current quote
    Then all Replacement Cost records should match the Excel records
    When I navigate to Underwriting Questions
    And I select all Underwriting Questions answers from Excel
    Then all Underwriting Questions answers should match Excel
    When I navigate to Underwriting Notes
    Then the Underwriting Notes page should be displayed
    When I navigate to Carrier Submission
    And I select all Carriers from Excel in the current quote
    Then all selected Carriers should match the Excel records
    When I navigate to Quote Premium
    And I get the premium on Quote Premium
    And I cancel the quote from Quote Premium
