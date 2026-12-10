from copy import deepcopy
from unittest.mock import Mock, patch

import pytest
from openpyxl import Workbook
from pytest_bdd import scenario

from pages.crime_page import REMARKS_POLICY, CrimePage
from steps.crime_steps import _load_crime_records
from utilities.excel_reader import ExcelReader


@scenario("../features/crime.feature", "Save all Crime records from Excel in one quote")
def test_crime():
    pass


class TestCrimeUnit:
    """Run with --noconftest to bypass quote fixtures and artifact cleanup hooks."""

    @pytest.fixture
    def records(self):
        with ExcelReader() as reader:
            rows = reader.get_sheet_records("Crime", "TestScenario_1")
        assert rows
        return deepcopy(rows)

    def test_existing_workbook(self, records):
        CrimePage._validate_records(records)
        assert len(records[0]) == 20
        assert REMARKS_POLICY == "last"

    def test_reader_preserves_all_records(self, records):
        rows = [records[0], dict(records[0], coverage_location="unit-test location")]
        with patch("steps.crime_steps.ExcelReader") as reader:
            reader.return_value.__enter__.return_value.get_sheet_records.return_value = rows
            assert _load_crime_records("unit-test scenario") is rows
            reader.return_value.__enter__.return_value.get_sheet_records.assert_called_once_with(
                "Crime", "unit-test scenario"
            )

    def test_excel_reader_matches_multiple_rows_without_saving_workbook(self, records):
        first = records[0]
        second = dict(first, coverage_location="unit-test location", computer_fraud_limit=123)
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Crime"
        sheet.append(["Test Scenario ID", *first.keys()])
        sheet.append(["unit-test scenario", *first.values()])
        sheet.append(["different scenario", *first.values()])
        sheet.append(["unit-test scenario", *second.values()])
        reader = object.__new__(ExcelReader)
        reader.workbook = workbook
        try:
            assert reader.get_sheet_records("Crime", "unit-test scenario") == [first, second]
            assert reader.get_sheet_records("Crime", "missing scenario") == []
            with pytest.raises(ValueError, match="not found"):
                reader.get_sheet_records("Missing Crime", "unit-test scenario")
        finally:
            workbook.close()

    def test_reader_missing_scenario(self):
        with patch("steps.crime_steps.ExcelReader") as reader:
            reader.return_value.__enter__.return_value.get_sheet_records.return_value = []
            with pytest.raises(ValueError, match="Scenario ID"):
                _load_crime_records("missing scenario")

    def test_reader_missing_sheet_propagates(self):
        with patch("steps.crime_steps.ExcelReader") as reader:
            reader.return_value.__enter__.return_value.get_sheet_records.side_effect = ValueError("Sheet missing")
            with pytest.raises(ValueError, match="Sheet missing"):
                _load_crime_records("unit-test scenario")

    @pytest.mark.parametrize(
        "key,value",
        [
            ("coverage_location", None),
            ("crime_coverage", None),
            ("crime_coverage", "No"),
            ("forgery_limit", "invalid"),
            ("computer_fraud_limit", True),
            ("computer_fraud_limit", "#REF!"),
        ],
    )
    def test_invalid_data(self, records, key, value):
        records[0][key] = value
        with pytest.raises(ValueError):
            CrimePage._validate_records(records)

    def test_missing_column(self, records):
        del records[0]["computer_fraud_limit"]
        with pytest.raises(ValueError, match="missing Excel columns: computer_fraud_limit"):
            CrimePage._validate_records(records)

    def test_duplicate_locations(self, records):
        with pytest.raises(ValueError, match="duplicate Coverage Location"):
            CrimePage._validate_records([records[0], records[0]])

    def test_blank_optional_is_preserved(self, records):
        records[0]["computer_fraud_limit"] = None
        original = deepcopy(records)
        CrimePage._validate_records(records)
        assert records == original

    def test_hash_prefixed_remarks_are_not_mistaken_for_formula_errors(self, records):
        records[0]["remarks"] = "# inspection note"
        CrimePage._validate_records(records)
        assert CrimePage._select_remarks(records) == "# inspection note"

    @pytest.mark.parametrize(
        "policy,values,expected",
        [
            ("first", ["first remark", "last remark"], "first remark"),
            ("last", ["first remark", "last remark"], "last remark"),
            ("last", ["first remark", None], ""),
            ("first", [None, "last remark"], ""),
            ("error", ["same", "same"], "same"),
            ("error", [None, "same", ""], "same"),
            ("error", [None, "", "  "], ""),
            ("first", ["single"], "single"),
            ("last", ["single"], "single"),
            ("error", ["single"], "single"),
        ],
    )
    def test_remarks(self, policy, values, expected):
        assert CrimePage._select_remarks([{"remarks": value} for value in values], policy) == expected

    def test_conflicting_remarks(self):
        with pytest.raises(ValueError, match="Conflicting"):
            CrimePage._select_remarks([{"remarks": "one"}, {"remarks": "two"}], "error")

    def test_invalid_policy(self):
        with pytest.raises(ValueError, match="policy"):
            CrimePage._select_remarks([{"remarks": "one"}], "unknown")

    def test_empty_records(self):
        with pytest.raises(ValueError, match="No Crime records"):
            CrimePage._validate_records([])

    @pytest.mark.parametrize("value,expected", [("$24,000", "24000"), (24000, "24000"), ("100.25", "100.25"), (0, "0")])
    def test_currency(self, value, expected):
        assert str(CrimePage._amount(value)) == expected

    @pytest.mark.parametrize("value", [True, "abc100", "1,00", "NaN", "-100", "1.234"])
    def test_invalid_currency(self, value):
        with pytest.raises(ValueError):
            CrimePage._amount(value)

    def test_sequential_records_and_separate_remarks(self, records):
        rows = [records[0], dict(records[0], coverage_location="unit-test location", remarks="last remark")]
        page = object.__new__(CrimePage)
        page._editor = Mock()
        page._rows = Mock()
        trace = []
        page._add_record = lambda row, index: trace.append(("location", index, row))
        page._fill_remarks = lambda value: trace.append(("remarks", value))
        with patch("pages.crime_page.expect"):
            page.add_crime(rows)
        assert trace == [("location", 0, rows[0]), ("location", 1, rows[1]), ("remarks", "last remark")]

    def test_failure_stops_later_locations_and_remarks(self, records):
        rows = [records[0], dict(records[0], coverage_location="unit-test location")]
        page = object.__new__(CrimePage)
        page._editor = Mock()
        page._rows = Mock()
        page._add_record = Mock(side_effect=ValueError("operation failed"))
        page._fill_remarks = Mock()
        with patch("pages.crime_page.expect"), pytest.raises(ValueError, match="operation failed"):
            page.add_crime(rows)
        page._add_record.assert_called_once_with(rows[0], 0)
        page._fill_remarks.assert_not_called()

    def test_coverage_groups_complete_in_order(self, records):
        page = object.__new__(CrimePage)
        page._location = Mock()
        page._class_code = Mock()
        page._required = Mock(return_value=False)
        page._dropdown = lambda prefix: prefix
        page._limit = lambda prefix, label: prefix or label
        trace = []
        page._select = lambda control, key, value: trace.append((key, value))
        page._fill_limit = lambda control, key, value: trace.append((key, value))
        page._verify_record = Mock()
        with patch("pages.crime_page.expect"):
            page._fill_record(records[0])
        expected = ["coverage_location"]
        for type_key, _, limit_key, _, deductible_key, _ in CrimePage._COVERAGE_GROUPS:
            expected.extend(([type_key] if type_key else []) + [limit_key, deductible_key])
        assert trace == [(key, records[0][key]) for key in expected]
        assert len(expected) == 18
        page._verify_record.assert_called_once_with(records[0])

    def test_required_class_code_stops_without_fabrication(self, records):
        page = object.__new__(CrimePage)
        page._location = Mock()
        page._class_code = Mock()
        page._class_code.input_value.return_value = ""
        page._required = Mock(return_value=True)
        page._select = Mock()
        page._fill_limit = Mock()
        with patch("pages.crime_page.expect"), pytest.raises(ValueError, match="Class Code is required"):
            page._fill_record(records[0])
        page._class_code.fill.assert_not_called()
        page._fill_limit.assert_not_called()

    def test_blank_optional_does_not_select_or_fill(self):
        page = object.__new__(CrimePage)
        page._required = Mock(return_value=False)
        control = Mock()
        with patch("pages.crime_page.expect"):
            page._select(control, "forgery_deductible", None)
            page._fill_limit(control, "forgery_limit", "")
        control.select_option.assert_not_called()
        control.fill.assert_not_called()

    def test_blank_required_is_not_substituted(self):
        page = object.__new__(CrimePage)
        page._required = Mock(return_value=True)
        control = Mock()
        with patch("pages.crime_page.expect"), pytest.raises(ValueError, match="blank in Excel"):
            page._select(control, "coverage_location", None)
        control.select_option.assert_not_called()

    def test_unsupported_dropdown_is_not_substituted(self):
        page = object.__new__(CrimePage)
        page._required = Mock(return_value=False)
        control = Mock()
        control.locator.return_value.all_text_contents.return_value = ["Select", "Blanket", "Schedule"]
        with patch("pages.crime_page.expect"), pytest.raises(ValueError, match="supported option"):
            page._select(control, "coverages_employee_theft", "Blank")
        control.select_option.assert_not_called()

    def test_verify_checks_computer_fraud_from_its_own_columns(self, records):
        row = records[0]
        page = object.__new__(CrimePage)
        page._location = "location control"
        page._dropdown = lambda prefix: prefix
        page._limit = lambda prefix, label: prefix or label
        page._verify_select = Mock()
        page._verify_amount = Mock()
        page._verify_record(row)
        assert page._verify_amount.call_count == 7
        page._verify_amount.assert_any_call("Computer Fraud", row["computer_fraud_limit"])
        page._verify_select.assert_any_call("Crm_CompFraudDed", row["computer_fraud_deductible"])

    def test_add_record_saves_then_reopens_before_returning(self, records):
        page = object.__new__(CrimePage)
        page._add_new = Mock()
        page._editor = Mock()
        page._rows = Mock()
        page._editor.locator.return_value.count.return_value = 0
        trace = []
        page._wait_for_angular = Mock()
        page._add_new.click.side_effect = lambda: trace.append("add")
        page._fill_record = lambda row: trace.append(("fill", row))
        page._editor.get_by_role.return_value.click.side_effect = lambda: trace.append("save")
        page._verify_saved_record = lambda index, row: trace.append(("reopen and verify", index, row))
        with patch("pages.crime_page.expect"):
            page._add_record(records[0], 0)
        assert trace == ["add", ("fill", records[0]), "save", ("reopen and verify", 0, records[0])]
        page._editor.get_by_role.assert_called_once_with("button", name="Save", exact=True)

    def test_save_validation_error_stops_reopen(self, records):
        page = object.__new__(CrimePage)
        page._add_new = Mock()
        page._editor = Mock()
        page._rows = Mock()
        page._wait_for_angular = Mock()
        page._fill_record = Mock()
        page._verify_saved_record = Mock()
        page._editor.locator.return_value.count.return_value = 1
        page._editor.locator.return_value.all_text_contents.return_value = ["Class Code: Field is mandatory"]
        with patch("pages.crime_page.expect"), pytest.raises(ValueError, match="Class Code: Field is mandatory"):
            page._add_record(records[0], 0)
        page._verify_saved_record.assert_not_called()
