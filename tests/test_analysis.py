import unittest
import pandas as pd
from src.analysis import validate_data, DataValidationError, load_config

class TestLibraryStatistics(unittest.TestCase):
    def setUp(self):
        self.valid = pd.DataFrame({
            "record_id":[1,2,3,4,5,6],
            "month":[1,2,3,4,5,6],
            "membership_type":["Student","Student","Faculty","Faculty","Public","Public"],
            "books_borrowed":[10,12,8,9,7,11],
            "borrowing_days":[5,6,4,5,8,9]
        })

    def test_valid_data_passes(self):
        self.assertTrue(validate_data(self.valid))

    def test_empty_data_fails(self):
        with self.assertRaises(DataValidationError):
            validate_data(self.valid.iloc[0:0])

    def test_missing_column_fails(self):
        with self.assertRaises(DataValidationError):
            validate_data(self.valid.drop(columns=["books_borrowed"]))

    def test_duplicate_id_fails(self):
        bad=self.valid.copy()
        bad.loc[1,"record_id"]=1
        with self.assertRaises(DataValidationError):
            validate_data(bad)

    def test_invalid_month_fails(self):
        bad=self.valid.copy()
        bad.loc[0,"month"]=13
        with self.assertRaises(DataValidationError):
            validate_data(bad)

    def test_negative_duration_fails(self):
        bad=self.valid.copy()
        bad.loc[0,"borrowing_days"]=-2
        with self.assertRaises(DataValidationError):
            validate_data(bad)

    def test_invalid_alpha_fails(self):
        with self.assertRaises(ValueError):
            load_config_path = load_config
            # validation is exercised through a temporary JSON file in separate integration use
            import tempfile, json, os
            with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
                json.dump({"significance_level":1.5}, f)
                name=f.name
            try:
                load_config(name)
            finally:
                os.unlink(name)

if __name__ == "__main__":
    unittest.main()
