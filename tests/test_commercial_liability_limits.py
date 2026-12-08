from pytest_bdd import scenario


@scenario(
    "../features/commercial_liability_limits.feature",
    "Enter Commercial Liability Limits from Excel",
)
def test_commercial_liability_limits():
    pass
