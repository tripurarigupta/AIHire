import pytest
from app.utils.matching_engine import calculate_keyword_match


# 1. UNIT TESTS: ATS Keyword Matching Engine

@pytest.mark.parametrize("resume_skills,job_skills,expected_score", [
    ("Python, FastAPI, PostgreSQL", "Python, FastAPI, PostgreSQL", 100.0),
    ("python, fastapi", "PYTHON, FASTAPI", 100.0),
    ("  Python ,  React  ", "Python, React", 100.0),
    ("Python", "Python, FastAPI, Docker, AWS", 25.0),
    ("Java, Spring Boot", "Python, FastAPI", 0.0),
    ("", "Python, FastAPI", 0.0),
    ("Python, FastAPI", "", 0.0),
])
def test_calculate_keyword_match(resume_skills, job_skills, expected_score):
    score = calculate_keyword_match(resume_skills, job_skills)
    assert score == expected_score



# 2. INTEGRATION TESTS: Auth & JWT Security

def test_register_candidate_success(client):
    res = client.post("/auth/register", json={
        "full_name": "Tripurari Test",
        "email": "tripurari@test.com",
        "password": "StrongPassword123!",
        "role": "candidate",
    })
    assert res.status_code == 201
    body = res.json()
    assert body["email"] == "tripurari@test.com"
    assert body["full_name"] == "Tripurari Test"
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_duplicate_email_returns_409(client):
    payload = {
        "full_name": "User One",
        "email": "duplicate@test.com",
        "password": "Password123!",
        "role": "candidate",
    }
    first = client.post("/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post("/auth/register", json=payload)
    assert second.status_code == 409


def test_login_success_and_get_me(client):
    client.post("/auth/register", json={
        "full_name": "Login User",
        "email": "login@test.com",
        "password": "Password123!",
        "role": "recruiter",
    })
    login_res = client.post("/auth/login", data={
        "username": "login@test.com",
        "password": "Password123!",
    })
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    assert login_res.json()["token_type"] == "bearer"

    me_res = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "login@test.com"
    assert me_res.json()["role"] == "recruiter"


def test_login_wrong_password_returns_401(client):
    client.post("/auth/register", json={
        "full_name": "Wrong Pass User",
        "email": "wrongpass@test.com",
        "password": "CorrectPassword123!",
        "role": "candidate",
    })
    res = client.post("/auth/login", data={
        "username": "wrongpass@test.com",
        "password": "WrongPassword999!",
    })
    assert res.status_code == 401


def test_get_me_without_token_returns_401(client):
    res = client.get("/auth/me")
    assert res.status_code == 401
