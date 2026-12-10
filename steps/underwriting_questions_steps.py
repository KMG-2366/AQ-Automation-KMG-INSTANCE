from pytest_bdd import then, when

from pages.underwriting_questions_page import UnderwritingQuestionsPage
from utilities.scenario_data import UNDERWRITING_QUESTION


@when("I navigate to Underwriting Questions")
def navigate_to_underwriting_questions(authenticated_page):
    UnderwritingQuestionsPage(authenticated_page).open_underwriting_questions()


@when("I select all Underwriting Questions answers from Excel")
def select_underwriting_questions_answers(authenticated_page):
    answers = dict(UNDERWRITING_QUESTION)
    assert answers, "No Underwriting Question data was loaded for this Scenario ID."
    UnderwritingQuestionsPage(authenticated_page).select_answers(answers)


@then("all Underwriting Questions answers should match Excel")
def verify_underwriting_questions_answers(authenticated_page):
    answers = dict(UNDERWRITING_QUESTION)
    assert UnderwritingQuestionsPage(authenticated_page).matches_answers(answers), (
        "Underwriting Questions answers did not match Excel data."
    )
