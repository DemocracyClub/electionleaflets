from datetime import date

from leaflets.people_choices import choose_one_candidacy_per_person


def _ballot(election_date, person_id, name, party="party:90"):
    election_id = f"local.example.{election_date}"
    return {
        "ballot_paper_id": f"{election_id}.ward",
        "election": {
            "election_id": election_id,
            "name": "Example local election",
            "election_date": election_date,
        },
        "post": {"label": "Example ward"},
        "candidacies": [
            {
                "party": {"legacy_slug": party, "name": "Liberal Democrats"},
                "person": {"id": person_id, "name": name},
            }
        ],
    }


def test_same_person_on_three_ballots_is_one_choice():
    ballots = [
        _ballot("2022-05-05", 9158, "Jamie Leon Dalzell"),
        _ballot("2024-05-02", 9158, "Jamie Leon Dalzell"),
        _ballot("2025-05-01", 9158, "Jamie Leon Dalzell"),
    ]
    chosen = choose_one_candidacy_per_person(
        ballots, party=["party:90"], for_date=date(2024, 4, 1)
    )
    assert len(chosen) == 1
    assert chosen[0]["person"]["id"] == 9158
    assert (
        chosen[0]["ballot"]["ballot_paper_id"]
        == "local.example.2024-05-02.ward"
    )


def test_without_a_leaflet_date_the_latest_election_is_kept():
    ballots = [
        _ballot("2022-05-05", 9158, "Jamie Leon Dalzell"),
        _ballot("2025-05-01", 9158, "Jamie Leon Dalzell"),
    ]
    chosen = choose_one_candidacy_per_person(ballots)
    assert chosen[0]["ballot"]["election_id"] == "local.example.2025-05-01"


def test_different_people_stay_separate():
    ballots = [
        _ballot("2024-05-02", 1, "Ada"),
        _ballot("2024-05-02", 2, "Grace"),
    ]
    # Two candidacies on one ballot.
    ballots[0]["candidacies"].append(ballots[1]["candidacies"][0])
    chosen = choose_one_candidacy_per_person([ballots[0]], party=["party:90"])
    assert sorted(person["person"]["id"] for person in chosen) == [1, 2]


def test_other_parties_are_left_out():
    ballots = [_ballot("2024-05-02", 1, "Ada", party="party:53")]
    assert choose_one_candidacy_per_person(ballots, party=["party:90"]) == []


def test_source_candidacy_is_not_mutated():
    ballot = _ballot("2024-05-02", 1, "Ada")
    choose_one_candidacy_per_person([ballot])
    assert "ballot" not in ballot["candidacies"][0]
