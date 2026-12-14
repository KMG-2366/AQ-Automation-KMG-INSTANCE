Feature: Locations

  Scenario: Save all Locations from Excel in one quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to Locations
    And I save all Locations from Excel in the current quote
    Then all Locations should match the Excel records
    When I refresh Property Insight once for the saved Locations
    Then all Locations should match the Excel records
    And I cancel the current quote
