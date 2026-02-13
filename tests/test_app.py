from flask import request

from server import app


def test_homepage():
    """Test the homepage works (HTTP status 200 OK)"""
    with app.test_client() as c:
        resp = c.get("/")
        assert resp.status_code == 200


def test_login():
    """Tests a login action"""
    with app.test_client() as c:
        resp = c.post(
            "/login", data={"email": "john@simplylift.co"}, follow_redirects=True
        )
        # We should be redirected to the summary page
        assert request.path == "/summary"
        # The status code should be 200 OK
        assert resp.status_code == 200
        # The email of the user logged in is displayed on the page
        assert "john@simplylift.co" in resp.data.decode()


def test_login_invalid_email_returns_401():
    """Invalid emails should return HTTP 401"""
    with app.test_client() as c:
        resp = c.post("/login", data={"email": "unknown@example.com"})
        assert resp.status_code == 401
        assert "email was not found" in resp.data.decode().lower()


def test_book_valid_competition_shows_form():
    """Logged in user can access booking form for a valid competition"""
    with app.test_client() as c:
        c.post("/login", data={"email": "john@simplylift.co"})
        resp = c.get("/book/Spring%20Festival")
        assert resp.status_code == 200
        assert "Spring Festival" in resp.data.decode()


def test_book_invalid_competition_returns_404():
    """Invalid competition should return HTTP 404"""
    with app.test_client() as c:
        c.post("/login", data={"email": "john@simplylift.co"})
        resp = c.get("/book/Unknown%20Event")
        assert resp.status_code == 404


def test_book_past_competition_returns_403():
    """Past competition should return HTTP 403"""
    with app.test_client() as c:
        c.post("/login", data={"email": "john@simplylift.co"})
        resp = c.get("/book/Fall%20Classic")
        assert resp.status_code == 403


def test_booking_updates_points_and_spots():
    """Successful booking updates points and spots"""
    with app.test_client() as c:
        c.post("/login", data={"email": "john@simplylift.co"})
        resp = c.post(
            "/book",
            data={"competition": "Spring Festival", "spots": "1"},
        )
        assert resp.status_code == 200
        page = resp.data.decode()
        assert "Points available: 12" in page
        assert "Number of spots available: 24" in page


def test_booking_more_than_12_spots_forbidden():
    """Cannot book more than 12 spots"""
    with app.test_client() as c:
        c.post("/login", data={"email": "john@simplylift.co"})
        resp = c.post(
            "/book",
            data={"competition": "Spring Festival", "spots": "13"},
        )
        assert resp.status_code == 403


def test_booking_more_than_points_forbidden():
    """Cannot book more spots than available points"""
    with app.test_client() as c:
        c.post("/login", data={"email": "admin@irontemple.com"})
        resp = c.post(
            "/book",
            data={"competition": "Spring Festival", "spots": "5"},
        )
        assert resp.status_code == 403


def test_booking_more_than_available_spots_forbidden(monkeypatch):
    """Cannot book more spots than available in competition"""
    def limited_competitions():
        return [
            {
                "name": "Spring Festival",
                "date": "2026-03-27 10:00:00",
                "spotsAvailable": "1",
            }
        ]

    monkeypatch.setattr("server.get_competitions", limited_competitions)

    with app.test_client() as c:
        c.post("/login", data={"email": "john@simplylift.co"})
        resp = c.post(
            "/book",
            data={"competition": "Spring Festival", "spots": "2"},
        )
        assert resp.status_code == 403


def test_booking_invalid_competition_returns_404():
    """Invalid competition in booking POST should return 404"""
    with app.test_client() as c:
        c.post("/login", data={"email": "john@simplylift.co"})
        resp = c.post(
            "/book",
            data={"competition": "Unknown Event", "spots": "1"},
        )
        assert resp.status_code == 404


def test_clubs_list_visible():
    """Any user can see list of clubs and points"""
    with app.test_client() as c:
        resp = c.get("/clubs")
        assert resp.status_code == 200
        page = resp.data.decode()
        assert "Simply Lift" in page
        assert "Points: 13" in page
