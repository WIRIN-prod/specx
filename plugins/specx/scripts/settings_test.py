import json
import os
import tempfile
import unittest

from settings import SettingsError, load_settings

MODELS = {"planner": "model-a", "executor": "model-b", "verifier": "model-c"}


class LoadSettingsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "settings.json")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, text):
        with open(self.path, "w") as f:
            f.write(text)

    def write_json(self, data):
        self.write(json.dumps(data))

    def test_valid_file(self):
        self.write_json({"question_level": "balanced", "models": MODELS})
        s = load_settings(self.path)
        self.assertEqual(s.question_level, "balanced")
        self.assertEqual(s.planner, "model-a")
        self.assertEqual(s.executor, "model-b")
        self.assertEqual(s.verifier, "model-c")

    def test_file_missing(self):
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(
            str(cm.exception),
            f"SpecX settings not found at {self.path}. Run SpecX init.",
        )

    def test_invalid_json(self):
        self.write("{not json")
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertTrue(
            str(cm.exception).startswith("SpecX settings are not valid JSON: ")
        )

    def test_path_is_directory(self):
        os.mkdir(self.path)
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(
            str(cm.exception),
            f"SpecX settings not found at {self.path}. Run SpecX init.",
        )

    def test_invalid_utf8(self):
        with open(self.path, "wb") as f:
            f.write(b"\xff\xfe{}")
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertTrue(
            str(cm.exception).startswith("SpecX settings are not valid JSON: ")
        )

    def test_model_not_string(self):
        models = dict(MODELS, executor=5)
        self.write_json({"question_level": "full", "models": models})
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(str(cm.exception), "models.executor must be a string.")

    def test_top_level_not_object(self):
        self.write_json([{"question_level": "full", "models": MODELS}])
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(str(cm.exception), "SpecX settings must be a JSON object.")

    def test_models_checked_before_question_level(self):
        self.write_json({"question_level": "loud", "models": None})
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(str(cm.exception), "models must be a JSON object.")

    def test_models_not_object(self):
        self.write_json({"question_level": "full", "models": list(MODELS.values())})
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(str(cm.exception), "models must be a JSON object.")

    def test_models_null_or_missing(self):
        self.write_json({"question_level": "full", "models": None})
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(str(cm.exception), "models must be a JSON object.")
        self.write_json({"question_level": "full"})
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(str(cm.exception), "models must be a JSON object.")

    def test_bad_question_level(self):
        self.write_json({"question_level": "loud", "models": MODELS})
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(
            str(cm.exception),
            "question_level must be minimal, balanced, or full.",
        )

    def test_missing_model_key(self):
        models = dict(MODELS)
        del models["executor"]
        self.write_json({"question_level": "full", "models": models})
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(str(cm.exception), "models.executor is required.")

    def test_empty_model_value(self):
        models = dict(MODELS, verifier="   ")
        self.write_json({"question_level": "full", "models": models})
        with self.assertRaises(SettingsError) as cm:
            load_settings(self.path)
        self.assertEqual(str(cm.exception), "models.verifier must not be empty.")


if __name__ == "__main__":
    unittest.main()
