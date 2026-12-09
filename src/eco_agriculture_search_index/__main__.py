"""Run a small field and crop lookup example."""

import json
import os
import tempfile

from . import AgricultureField, AgricultureSearchIndex


def main() -> None:
    descriptor, database = tempfile.mkstemp(suffix=".sqlite")
    os.close(descriptor)
    try:
        index = AgricultureSearchIndex(database)
        index.index_field(
            AgricultureField(
                field_id="FIELD-027",
                field_name="North Meadow",
                crop="winter wheat",
                variety="Skyfall",
                region="East Anglia",
                soil_type="clay loam",
                season="winter",
                notes="Cover crop rotation and drainage inspection",
            )
        )
        for result in index.search("East Anglia wheat", limit=3):
            print(json.dumps({"field": result.document, "score": round(result.score, 3)}))
    finally:
        if os.path.exists(database):
            os.unlink(database)


if __name__ == "__main__":
    main()
