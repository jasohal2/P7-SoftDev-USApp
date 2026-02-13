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
