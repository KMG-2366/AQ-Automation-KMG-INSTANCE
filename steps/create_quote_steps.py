from pytest_bdd import given, then, when

from pages.quote_page import QuotePage
from utilities.scenario_data import QUOTE_GENERATION

# ============================================================
# AUTHENTICATION
# ============================================================


@given("I am logged into Agency AQ")
def logged_into_aq(authenticated_page):

    # The authenticated_page fixture handles login.
    # No additional action is required here.

    assert authenticated_page is not None


# ============================================================
# CREATE QUOTE
# ============================================================


@when("I create a new quote")
def create_new_quote(authenticated_page):

    quote_page = QuotePage(authenticated_page)

    # TODO:
    # Replace these dictionary keys with the exact
    # normalized Excel column names.

    value_1 = QUOTE_GENERATION["line_of_business"]

    value_2 = QUOTE_GENERATION["primary_state"]

    quote_page.create_quote(value_1=value_1, value_2=value_2)


# ============================================================
# NAVIGATE TO FULL QUOTE
# ============================================================


@when("I navigate to the full quote page")
def navigate_to_full_quote(authenticated_page):

    quote_page = QuotePage(authenticated_page)

    quote_page.navigate_to_full_quote()


# ============================================================
# VERIFY FULL QUOTE PAGE
# ============================================================


@then("the full quote page should be displayed")
def verify_full_quote_page(authenticated_page):

    quote_page = QuotePage(authenticated_page)

    assert quote_page.is_full_quote_page_open(), (
        f"Full Quote page was not opened successfully. Current URL: {authenticated_page.url}"
    )


@when("I cancel the current quote")
@then("I cancel the current quote")
def cancel_current_quote(authenticated_page):
    QuotePage(authenticated_page).cancel_quote()
