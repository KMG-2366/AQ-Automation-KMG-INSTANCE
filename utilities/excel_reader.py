import re
from pathlib import Path

from openpyxl import load_workbook

from utilities.config import Config


class ExcelReader:
    def __init__(self, file_path=None, source_sheet="Quote Generation"):

        self.file_path = Path(file_path or Config.EXCEL_FILE)
        self.source_sheet = source_sheet

        if not self.file_path.exists():
            raise FileNotFoundError(f"Excel file not found: {self.file_path}")

        self.workbook = load_workbook(filename=self.file_path, read_only=True, data_only=True)

        if self.source_sheet not in self.workbook.sheetnames:
            self.workbook.close()

            raise ValueError(f"Source sheet '{self.source_sheet}' not found in workbook.")

    @staticmethod
    def _normalize_header(header):

        if header is None:
            return None

        header = str(header).strip()

        header = re.sub(r"[^a-zA-Z0-9]+", "_", header)

        return header.strip("_").lower()

    @staticmethod
    def _normalize_scenario_id(scenario_id):

        if scenario_id is None:
            return None

        return str(scenario_id).strip()

    def get_runnable_scenario_ids(self, execution_column="execution"):
        """Return ordered Scenario IDs from the source sheet marked for execution."""

        sheet = self.workbook[self.source_sheet]
        headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), None)

        if not headers:
            return []

        normalized_headers = [self._normalize_header(header) for header in headers]
        target_col = self._normalize_header(execution_column)

        exec_col_idx = None
        for idx, header in enumerate(normalized_headers):
            if header in (target_col, "execute"):
                exec_col_idx = idx
                break

        scenario_ids = []
        for row in sheet.iter_rows(min_row=2, values_only=True):
            if not row:
                continue

            scenario_id = self._normalize_scenario_id(row[0])
            if not scenario_id:
                continue

            if exec_col_idx is not None:
                flag = row[exec_col_idx] if exec_col_idx < len(row) else None
                flag_value = str(flag).strip().lower() if flag is not None else ""
                if flag_value not in {"yes", "y", "true", "1"}:
                    continue

            if scenario_id not in scenario_ids:
                scenario_ids.append(scenario_id)

        return scenario_ids

    def get_scenario_data(self, scenario_id):
        """Return every matching record from each worksheet for a scenario."""

        scenario_id = self._normalize_scenario_id(scenario_id)

        if not scenario_id:
            raise ValueError("Scenario ID cannot be empty.")

        scenario_data = {}

        for sheet_name in self.workbook.sheetnames:
            records = self.get_sheet_records(sheet_name, scenario_id)
            if not records:
                continue

            scenario_data[sheet_name] = records

        if self.source_sheet not in scenario_data:
            raise ValueError(f"Scenario ID '{scenario_id}' not found in '{self.source_sheet}' sheet.")

        return scenario_data

    def get_sheet_records(self, sheet_name, scenario_id):
        """Return every record in a sheet matching the selected Scenario ID."""

        scenario_id = self._normalize_scenario_id(scenario_id)

        if not scenario_id:
            raise ValueError("Scenario ID cannot be empty.")

        if sheet_name not in self.workbook.sheetnames:
            raise ValueError(f"Sheet '{sheet_name}' not found in workbook.")

        sheet = self.workbook[sheet_name]
        headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), None)

        if not headers:
            return []

        normalized_headers = [self._normalize_header(header) for header in headers]
        records = []

        for row in sheet.iter_rows(min_row=2, values_only=True):
            if not row or self._normalize_scenario_id(row[0]) != scenario_id:
                continue

            module_data = {}
            for index, header in enumerate(normalized_headers[1:], start=1):
                if header is None:
                    continue

                module_data[header] = row[index] if index < len(row) else None

            records.append(module_data)

        return records

    def close(self):

        self.workbook.close()

    def __enter__(self):

        return self

    def __exit__(self, exc_type, exc_value, traceback):

        self.close()
