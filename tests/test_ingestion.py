from backend.ingestion import year_from_wikidata


def test_year_from_date():
    assert year_from_wikidata("+1789-07-14T00:00:00Z") == 1789


def test_year_missing():
    assert year_from_wikidata(None) is None
