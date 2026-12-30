def year_from_wikidata(time):
    if time is None:
        return None
    return int(time[:5])