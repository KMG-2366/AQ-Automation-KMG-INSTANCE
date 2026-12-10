Feature: Carrier Submission

  Scenario: Select all Carriers from Excel in one quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to Carrier Submission
    And I select all Carriers from Excel in the current quote
    Then all selected Carriers should match the Excel records
    And I cancel the current quote
