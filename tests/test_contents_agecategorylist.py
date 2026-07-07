"""
Tests for the AgeCategoryList table.
This table was not part of the astrodb-template-db schema.
As data is added, update n_entries to reflect the expected count.
"""


def test_agecategorylist_table_exists(db):
    """Confirm AgeCategoryList was created in the database."""
    assert "AgeCategoryList" in db.metadata.tables.keys(), (
        "AgeCategoryList table not found — check that schema.yaml includes it"
    )


def test_agecategorylist_count(db):
    """Fresh database should have 0 entries in AgeCategoryList."""
    n_entries = db.query(db.AgeCategoryList).count()
    assert n_entries == 0, (
        f"Found {n_entries} entries in AgeCategoryList, expected 0 (empty database)"
    )
