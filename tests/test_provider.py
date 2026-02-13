from provider import get_clubs, get_competitions


def test_get_clubs_returns_data():
    clubs = get_clubs()
    assert isinstance(clubs, list)
    assert len(clubs) > 0
    assert all("name" in club and "email" in club and "points" in club for club in clubs)


def test_get_competitions_returns_data():
    competitions = get_competitions()
    assert isinstance(competitions, list)
    assert len(competitions) > 0
    assert all(
        "name" in comp and "date" in comp and "spotsAvailable" in comp
        for comp in competitions
    )
