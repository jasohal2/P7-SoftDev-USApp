from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, session, url_for

from provider import get_clubs, get_competitions

app = Flask(__name__)
# You should change the secret key in production!
app.secret_key = "something_special"

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def _find_club_by_email(email, clubs):
    return next((club for club in clubs if club["email"] == email), None)


def _find_competition_by_name(name, competitions):
    return next((comp for comp in competitions if comp["name"] == name), None)


def _is_competition_in_past(competition):
    competition_date = datetime.strptime(competition["date"], DATE_FORMAT)
    return competition_date < datetime.now()


@app.route("/")
def index():
    """Homepage"""
    return render_template("index.html")


@app.route("/login", methods=["POST"])
def login():
    """Use the session object to store the club information across requests"""

    clubs = get_clubs()
    email = request.form.get("email", "").strip()

    club = _find_club_by_email(email, clubs)
    if not club:
        return (
            render_template("index.html", error="Sorry, that email was not found."),
            401,
        )
    session["club"] = club

    return redirect(url_for("summary"))


@app.route("/summary")
def summary():
    """Custom "homepage" for logged in users"""
    club = session.get("club")
    if not club:
        flash("Please log in to continue.")
        return redirect(url_for("index"))
    competitions = get_competitions()

    return render_template("welcome.html", club=club, competitions=competitions)


@app.route("/book/<competition>")
def book(competition):
    """Book spots in a competition page"""
    club = session.get("club")
    if not club:
        flash("Please log in to continue.")
        return redirect(url_for("index"))

    competitions = get_competitions()
    found_competition = _find_competition_by_name(competition, competitions)
    if not found_competition:
        return render_template("error.html", message="Competition not found."), 404
    if _is_competition_in_past(found_competition):
        return (
            render_template("error.html", message="Competition is already over."),
            403,
        )

    return render_template("booking.html", club=club, competition=found_competition)


@app.route("/book", methods=["POST"])
def book_spots():
    """This page is only accessible through a POST request (form validation)"""
    club = session.get("club")
    if not club:
        flash("Please log in to continue.")
        return redirect(url_for("index"))
    competitions = get_competitions()
    competition_name = request.form.get("competition")
    competition = _find_competition_by_name(competition_name, competitions)

    if not competition:
        return render_template("error.html", message="Competition not found."), 404
    if _is_competition_in_past(competition):
        return (
            render_template("error.html", message="Competition is already over."),
            403,
        )

    try:
        spots_required = int(request.form.get("spots", "0"))
    except ValueError:
        return render_template("error.html", message="Invalid number of spots."), 403

    if spots_required <= 0:
        return render_template("error.html", message="Invalid number of spots."), 403
    if spots_required > 12:
        return (
            render_template(
                "error.html", message="You cannot book more than 12 spots."
            ),
            403,
        )

    club_points = int(club["points"])
    competition_spots = int(competition["spotsAvailable"])

    if spots_required > club_points:
        return (
            render_template("error.html", message="You do not have enough points."),
            403,
        )
    if spots_required > competition_spots:
        return (
            render_template("error.html", message="Not enough spots available."),
            403,
        )

    competition["spotsAvailable"] = str(competition_spots - spots_required)
    club["points"] = str(club_points - spots_required)
    session["club"] = club
    flash("Great-booking complete!")
    return render_template("welcome.html", club=club, competitions=competitions)


@app.route("/clubs")
def clubs():
    """List of clubs and their points"""
    clubs = get_clubs()
    return render_template("clubs.html", clubs=clubs)


@app.route("/logout")
def logout():
    """We delete session data in order to log the user out"""
    del session["club"]
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
