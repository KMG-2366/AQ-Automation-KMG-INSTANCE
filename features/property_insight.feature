
Feature: Property Insight

  Scenario: Fill data into property insight
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to the Property Insight
    Then the data should be added
