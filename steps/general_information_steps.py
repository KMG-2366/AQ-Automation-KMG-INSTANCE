from pytest_bdd import then, when

from pages.general_information_page import GeneralInformationPage
from utilities.scenario_data import GENERAL_INFORMATION


@when("I navigate to General Information")
def navigate_to_general_information(authenticated_page):
    GeneralInformationPage(authenticated_page).open_general_information()


@when("I select all General Information answers from Excel")
def select_general_information_answers(authenticated_page):
    answers = dict(GENERAL_INFORMATION)
    assert answers, "No General Information data was loaded for this Scenario ID."
    GeneralInformationPage(authenticated_page).select_answers(answers)


@then("all General Information answers should match Excel")
def verify_general_information_answers(authenticated_page):
    answers = dict(GENERAL_INFORMATION)
    assert GeneralInformationPage(authenticated_page).matches_answers(answers), (
        "General Information answers did not match Excel data."
    )
