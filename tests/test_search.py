import tempfile
import unittest
from pathlib import Path

from eco_agriculture_search_index import AgricultureField, AgricultureSearchIndex


class AgricultureSearchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary.name) / "fields.sqlite"
        self.index = AgricultureSearchIndex(self.database)
        self.index.index_field(
            AgricultureField("FIELD-01", "North Meadow", "winter wheat", "East Anglia", "clay loam", "winter", "Skyfall")
        )
        self.index.index_field(
            AgricultureField("FIELD-02", "South Orchard", "apples", "Kent", "loam", "summer", "Gala")
        )
        self.index.index_field(
            AgricultureField("FIELD-03", "West Field", "spring wheat", "East Anglia", "silt", "spring", notes="wheat monitoring")
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_crop_and_region_terms_rank_catalog_matches(self) -> None:
        results = self.index.search("winter wheat")
        self.assertEqual(results[0].document["field_id"], "FIELD-01")
        self.assertIn("wheat", results[0].matched_terms)

    def test_exact_filters_and_limit(self) -> None:
        results = self.index.search("field", filters={"crop": "apples"}, limit=1)
        self.assertEqual([result.document["field_id"] for result in results], ["FIELD-02"])

    def test_catalog_persists_and_reindex_replaces_terms(self) -> None:
        reopened = AgricultureSearchIndex(self.database)
        reopened.index_field(AgricultureField("FIELD-01", "North Meadow", "canola", "East Anglia"))
        self.assertEqual(reopened.search("Skyfall"), [])
        self.assertEqual(reopened.search("canola")[0].document["field_id"], "FIELD-01")

    def test_empty_query_and_remove(self) -> None:
        self.assertEqual(self.index.search("---"), [])
        self.assertTrue(self.index.remove_field("FIELD-02"))
        self.assertFalse(self.index.remove_field("FIELD-02"))
        self.assertEqual(self.index.search("apples"), [])

    def test_invalid_fields_and_limits_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            AgricultureField("FIELD", "", "wheat")
        with self.assertRaises(ValueError):
            self.index.search("wheat", limit=0)


if __name__ == "__main__":
    unittest.main()
