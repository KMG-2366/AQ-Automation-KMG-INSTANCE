Feature: Create Full Quote


  Scenario: Create a new full quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I enter Applicant Information from Excel
    And I navigate to Locations
    And I save all Locations from Excel in the current quote
    And I enter Property Insights data from Excel
    And I navigate to Prior History
    And I save all Prior History records from Excel in the current quote
    Then quote should be created