Feature: Property Insight

  Scenario: Fill data into property insight
    Given I am logged into Agency AQ
    When I create a new quote
    And I enter Applicant Information from Excel
    And I navigate to Locations
    And I refresh Property Insight once for the saved Locations
    And I navigate to the Property Insight
    Then the data should be added
    And I cancel the current quote
