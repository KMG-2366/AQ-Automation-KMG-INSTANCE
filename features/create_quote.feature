Feature: Create Quote


  Scenario: Create a new quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to the full quote page
    Then the full quote page should be displayed
    And I cancel the current quote