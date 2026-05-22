import pandas as pd
from typing import Optional

class DataManager:
    def __init__(self):
        self._excel_data: Optional[pd.DataFrame] = None
        self._excel_file_path: Optional[str] = None

    def load_excel(self, file_path: str) -> bool:
        try:
            self._excel_data = pd.read_excel(file_path)
            self._excel_file_path = file_path
            return True
        except Exception as e:
            print(f"Error loading Excel file: {e}")
            self._excel_data = None
            self._excel_file_path = None
            return False

    def get_excel_data(self) -> Optional[pd.DataFrame]:
        return self._excel_data

    def get_excel_columns(self) -> list[str]:
        if self._excel_data is not None:
            return self._excel_data.columns.tolist()
        return []

    def get_excel_file_path(self) -> Optional[str]:
        return self._excel_file_path

    def clear_excel_data(self):
        self._excel_data = None
        self._excel_file_path = None
