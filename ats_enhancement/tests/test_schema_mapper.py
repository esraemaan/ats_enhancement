import unittest
from ats_enhancement.utils.schema_mapper import ATS_DOCTYPES, get_doctype_schema, map_all_ats_doctypes


class TestSchemaMapper(unittest.TestCase):
    def test_invalid_or_missing_doctype(self):
        res_empty = get_doctype_schema("")
        self.assertFalse(res_empty["exists"])
        self.assertEqual(res_empty["fields"], [])

        res_fake = get_doctype_schema("NonExistentATS DocType 123")
        self.assertFalse(res_fake["exists"])

    def test_map_all_ats_doctypes_structure(self):
        mapping = map_all_ats_doctypes()
        self.assertEqual(list(mapping.keys()), ATS_DOCTYPES)
        for dt, info in mapping.items():
            self.assertIn("exists", info)
            self.assertIn("links", info)
            self.assertIn("fields", info)
