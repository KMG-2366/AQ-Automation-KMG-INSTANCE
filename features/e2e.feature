Feature: Create Full Quote


  Scenario: Create a new full quote
    Given I am logged into Agency AQ
    When I create a new quote
    And I enter the details
    Then quote should be created