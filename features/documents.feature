Feature: Documents

  Scenario: Upload Additional Information Form from Excel
    Given I am logged into Agency AQ
    When I create a new quote
    And I navigate to Applicant Information
    And I enter Applicant Information from Excel
    Then the Applicant Information should match Excel data
    When I navigate to Documents
    And I upload Documents from Excel
    Then the Documents should match Excel data
