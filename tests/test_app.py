
import pytest
import app as application


@pytest.fixture
def client(tmp_path):
    application.app.config["TESTING"] = True

    # Use a temporary database for testing
    application.DATABASE = tmp_path / "test_students.db"
    application.init_db()

    with application.app.test_client() as client:
        yield client


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"DevOpsify" in response.data


def test_add_student(client):
    response = client.post("/add", data={
        "name": "Rahul",
        "email": "rahul@example.com",
        "department": "MCA",
        "registration_number": "MCA001"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Rahul" in response.data


def test_edit_student(client):
    client.post("/add", data={
        "name": "Rahul",
        "email": "rahul@example.com",
        "department": "MCA",
        "registration_number": "MCA001"
    })

    response = client.post("/edit/1", data={
        "name": "Rahul Kumar",
        "email": "rahul@example.com",
        "department": "MCA",
        "registration_number": "MCA001"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Rahul Kumar" in response.data


def test_delete_student(client):
    client.post("/add", data={
        "name": "Rahul",
        "email": "rahul@example.com",
        "department": "MCA",
        "registration_number": "MCA001"
    })

    response = client.post("/delete/1", follow_redirects=True)

    assert response.status_code == 200
    assert b"Rahul" not in response.data
