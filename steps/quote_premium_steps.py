from pytest_bdd import when

from pages.quote_premium_page import QuotePremiumPage


@when("I navigate to Quote Premium")
def navigate_to_quote_premium(authenticated_page):
    QuotePremiumPage(authenticated_page).open_quote_premium()


@when("I get the premium on Quote Premium")
def get_premium_on_quote_premium(authenticated_page):
    QuotePremiumPage(authenticated_page).get_premium()


@when("I cancel the quote from Quote Premium")
def cancel_quote_from_quote_premium(authenticated_page):
    QuotePremiumPage(authenticated_page).cancel_quote_premium()
