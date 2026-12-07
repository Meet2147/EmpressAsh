"""Daily draw, journal stories, retired offers. Run with:  python -m pytest tests"""
import pytest
from fastapi.testclient import TestClient

from app import catalog, db, main, tarot

JSON = {"accept": "application/json"}


@pytest.fixture()
def client():
    with TestClient(main.app, base_url="https://example.test") as c:
        yield c


def test_every_card_has_an_affirmation():
    assert len(tarot.DECK) == 78
    assert all(c["affirmation"] for c in tarot.DECK)
    assert len({c["affirmation"] for c in tarot.DECK}) == 78


def test_one_draw_per_day(client):
    client.get("/daily-card")
    first = client.post("/daily-card/draw", headers=JSON).json()
    for _ in range(5):
        again = client.post("/daily-card/draw", headers=JSON).json()
        assert again["card"] == first["card"]
    page = client.get("/daily-card").text
    assert first["card"]["name"] in page and first["card"]["affirmation"] in page


def test_draws_are_random_across_visitors():
    names = set()
    for _ in range(12):
        with TestClient(main.app, base_url="https://example.test") as c:
            names.add(c.post("/daily-card/draw", headers=JSON).json()["card"]["name"])
    assert len(names) > 3


def test_cleared_cookies_keep_the_same_card(client):
    first = client.post("/daily-card/draw", headers=JSON).json()
    client.cookies.clear()
    # The browser still has the ID in local storage and sends it along.
    again = client.post("/daily-card/draw", data={"vid": first["vid"]}, headers=JSON).json()
    assert again["card"] == first["card"] and again["vid"] == first["vid"]


def test_draw_without_javascript_redirects(client):
    r = client.post("/daily-card/draw", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/daily-card"


def test_free_reading_and_bundles_are_gone(client):
    for path in ("/join", "/r/ASH-ABCDE", "/bundles"):
        r = client.get(path, follow_redirects=False)
        assert r.status_code == 301
    assert client.post("/join", data={"name": "x"}).status_code in (404, 405)
    assert not hasattr(catalog, "BUNDLES")
    home = client.get("/").text
    assert "free first reading" not in home.lower() and "/bundles" not in home


def admin_login(client):
    client.post("/admin/login", data={"password": "a-long-test-password"})


def test_journal_story_published_from_admin(client):
    admin_login(client)
    r = client.post("/admin/journal", data={"title": "The night the Moon card found me", "entry_date": "2026-12-01",
                                            "summary": "A note", "body": "Dear journal,\n\nThe *Moon* came again.",
                                            "published": "yes"}, follow_redirects=False)
    assert r.status_code == 303
    with db.conn() as c:
        slug = c.execute("SELECT slug FROM journal ORDER BY id DESC").fetchone()["slug"]
    client.cookies.clear()
    assert "The night the Moon card found me" in client.get("/stories").text
    page = client.get(f"/stories/{slug}").text
    assert "<em>Moon</em>" in page and "1 December 2026" in page


def test_draft_journal_entry_hidden(client):
    admin_login(client)
    client.post("/admin/journal", data={"title": "Private thoughts", "entry_date": "2026-12-02", "body": "Not yet"})
    with db.conn() as c:
        slug = c.execute("SELECT slug FROM journal WHERE title='Private thoughts'").fetchone()["slug"]
    client.cookies.clear()
    assert "Private thoughts" not in client.get("/stories").text
    assert client.get(f"/stories/{slug}").status_code == 404


def test_journal_needs_admin(client):
    client.cookies.clear()
    r = client.post("/admin/journal", data={"title": "x", "entry_date": "2026-12-01", "body": "y", "published": "yes"},
                    follow_redirects=False)
    assert r.status_code == 303
    assert "x" not in [s["title"] for s in main.all_stories()]
