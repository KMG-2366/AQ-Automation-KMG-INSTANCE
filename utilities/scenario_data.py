# ============================================================
# CENTRAL EXCEL DATA
# ============================================================

APPLICANT_INFORMATION = []
LOCATIONS = []
PROPERTY_INSIGHTS = []
CONTACT_INFORMATION = []
GENERAL_INFORMATION = []
PRIOR_HISTORY = []
COMMERCIAL_LIABILITY = []
GENERAL_LIABILITY_INFORMATION = []
PROPERTY_INFORMATION = []
BUSINESS_AUTO = []
CRIME = []
EXCESS_LIABILITY = []
INLAND_MARINE = []
REPLACEMENT_COST = []
UNDERWRITING_QUESTION = []
QUOTE_GENERATION = []
QUOTE_PREMIUM = []
QUOTE_UPLOAD_ACORD_GENERATION = []
DATA_IMPUTATION_CL = []
DATA_IMPUTATION_UQ = []
UNDERWRITER_PORTAL = []


# ============================================================
# SHEET MAPPING
# ============================================================

SHEET_DATA_MAPPING = {
    "Applicant Information": APPLICANT_INFORMATION,
    "Locations": LOCATIONS,
    "Property Insights": PROPERTY_INSIGHTS,
    "Contact Information": CONTACT_INFORMATION,
    "General Information": GENERAL_INFORMATION,
    "Prior History": PRIOR_HISTORY,
    "Commercial Liability": COMMERCIAL_LIABILITY,
    "General Liability Information": GENERAL_LIABILITY_INFORMATION,
    "Property Information": PROPERTY_INFORMATION,
    "Business Auto": BUSINESS_AUTO,
    "Crime": CRIME,
    "Excess Liability": EXCESS_LIABILITY,
    "Inland Marine": INLAND_MARINE,
    "Replacement Cost": REPLACEMENT_COST,
    "Underwriting Question": UNDERWRITING_QUESTION,
    "Quote Premium": QUOTE_PREMIUM,
    "Quote Generation": QUOTE_GENERATION,
    "Quote Upload Acord Generation": QUOTE_UPLOAD_ACORD_GENERATION,
    "Data Imputation CL": DATA_IMPUTATION_CL,
    "Data Imputation UQ": DATA_IMPUTATION_UQ,
    "Underwriter Portal": UNDERWRITER_PORTAL,
}


# ============================================================
# INITIALIZE DATA
# ============================================================


def initialize(scenario_data):
    """
    Initialize central sheet data for the selected Scenario ID.

    Args:
        scenario_data (dict):
            Data returned by ExcelReader, containing a list of records per sheet.
    """

    for sheet_name, data_dictionary in SHEET_DATA_MAPPING.items():
        data_dictionary.clear()

        data = scenario_data.get(sheet_name, [])
        if isinstance(data, dict):
            data_dictionary.append(data)
        else:
            data_dictionary.extend(data)
        print(f"Data for '{sheet_name}' sheet initialized: {data_dictionary}")
