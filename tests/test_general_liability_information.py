from pytest_bdd import scenario


@scenario(
    "../features/general_liability_information.feature",
    "Enter all General Liability Information records from Excel in one quote",
)
def test_general_liability_information():
    pass
