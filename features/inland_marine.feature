Feature: Inland Marine

  Scenario: Enter Inland Marine details from Excel
    Given I am logged into Agency AQ
    When I create a new quote
    And I complete Applicant Information from Excel
    And I navigate to Inland Marine
    And I enter Inland Marine details from Excel
    Then all Inland Marine records should match Excel data
