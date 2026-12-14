from pytest_bdd import then, when

from pages.underwriting_notes_page import UnderwritingNotesPage


@when("I navigate to Underwriting Notes")
def navigate_to_underwriting_notes(authenticated_page):
    UnderwritingNotesPage(authenticated_page).open_underwriting_notes()


@then("the Underwriting Notes page should be displayed")
def verify_underwriting_notes_page(authenticated_page):
    assert UnderwritingNotesPage(authenticated_page).is_underwriting_notes_open(), (
        "Underwriting Notes page did not open successfully."
    )
