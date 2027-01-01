"""Pick one candidacy per person for the leaflet upload buttons.

The candidates API returns one row per candidacy. The same person can stand
in several elections inside the upload window, and the buttons used to show
that person once for each row.
"""

from datetime import date, datetime


def _as_date(value):
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return date.fromisoformat(value[:10])
    return None


def _closer(new_date, old_date, target):
    """Whether new_date is a better election date than old_date."""
    if target is None:
        if new_date is None:
            return False
        if old_date is None:
            return True
        return new_date > old_date

    def distance(day):
        if day is None:
            return None
        return abs((day - target).days)

    new_distance = distance(new_date)
    old_distance = distance(old_date)
    if new_distance is None:
        return False
    if old_distance is None:
        return True
    if new_distance != old_distance:
        return new_distance < old_distance
    return new_date > old_date


def choose_one_candidacy_per_person(ballot_data, party=None, for_date=None):
    """Return one candidacy dict per person id.

    Each dict is a copy of the API candidacy plus a ``ballot`` summary.
    When a person has several candidacies, keep the election closest to
    ``for_date``. With no date, keep the latest election.
    """
    target = _as_date(for_date)
    chosen = {}
    for ballot in ballot_data:
        election_date = _as_date(
            (ballot.get("election") or {}).get("election_date")
        )
        for candidacy in ballot.get("candidacies") or []:
            if party and candidacy["party"]["legacy_slug"] not in party:
                continue
            person_id = candidacy["person"]["id"]
            record = dict(candidacy)
            record["ballot"] = {
                "ballot_paper_id": ballot["ballot_paper_id"],
                "ballot_title": (
                    f"{ballot['election']['name']}: {ballot['post']['label']}"
                ),
                "election_id": ballot["election"]["election_id"],
                "election_name": ballot["election"]["name"],
            }
            previous = chosen.get(person_id)
            if previous is None or _closer(election_date, previous[0], target):
                chosen[person_id] = (election_date, record)
    return [item[1] for item in chosen.values()]
