import os

# Use a separate in-memory database for testing
os.environ["DATABASE_URL"] = "sqlite://"

import pytest
from app import app, db, Note


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.app_context():
        db.drop_all()
        db.create_all()

        with app.test_client() as client:
            yield client

        db.session.remove()
        db.drop_all()


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


def test_create_note(client):
    response = client.post("/", data={
        "title": "Test Note",
        "content": "This is a test note"
    })

    assert response.status_code == 302

    with app.app_context():
        note = Note.query.first()
        assert note.title == "Test Note"


def test_empty_title(client):
    response = client.post("/", data={
        "title": "",
        "content": "Test content"
    })

    assert response.status_code == 302


def test_empty_content(client):
    response = client.post("/", data={
        "title": "Test Note",
        "content": ""
    })

    assert response.status_code == 302


def test_content_limit(client):
    response = client.post("/", data={
        "title": "Test Note",
        "content": "A" * 1001
    })

    assert response.status_code == 302


def test_note_not_found(client):
    response = client.get("/note/999")

    assert response.status_code == 404