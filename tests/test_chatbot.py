import json

import pytest

from app import create_app


@pytest.fixture()
def app():
    app = create_app()
    app.config.update(TESTING=True)
    return app


@pytest.fixture()
def client(app):
    return app.test_client()


def test_application_initialization(app):
    assert app is not None
    assert app.chatbot is not None


def test_homepage_response(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Hello! How can I help you today?" in response.data


def test_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_faq_endpoint(client):
    response = client.get("/api/faqs")
    payload = response.get_json()
    assert response.status_code == 200
    assert payload["count"] >= 40
    assert payload["faqs"]


def test_categories_endpoint(client):
    response = client.get("/api/categories")
    payload = response.get_json()
    assert response.status_code == 200
    assert payload["count"] == len(payload["categories"])


def test_valid_faq_question(client):
    response = client.post("/api/chat", json={"question": "How can I check my attendance?"})
    payload = response.get_json()
    assert response.status_code == 200
    assert payload["matched"] is True
    assert payload["category"] == "Attendance"


def test_alternate_question(client):
    response = client.post("/api/chat", json={"question": "How much attendance do I need?"})
    payload = response.get_json()
    assert payload["matched"] is True
    assert payload["category"] == "Attendance"


def test_capitalization(client):
    response = client.post("/api/chat", json={"question": "WHERE CAN I SEE MY ATTENDANCE?"})
    payload = response.get_json()
    assert payload["matched"] is True
    assert payload["category"] == "Attendance"


def test_punctuation(client):
    response = client.post("/api/chat", json={"question": "How can I... check my attendance!!!"})
    payload = response.get_json()
    assert payload["matched"] is True


def test_unknown_question(client):
    response = client.post("/api/chat", json={"question": "Explain quantum astrophysics and black holes"})
    payload = response.get_json()
    assert response.status_code == 200
    assert payload["matched"] is False
    assert "rephrase" in payload["answer"].lower()


def test_empty_question(client):
    response = client.post("/api/chat", json={"question": "   "})
    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_missing_question(client):
    response = client.post("/api/chat", json={"other": "hello"})
    assert response.status_code == 400
    assert "Missing" in response.get_json()["error"]


def test_invalid_json(client):
    response = client.post("/api/chat", data="not-json", content_type="text/plain")
    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_similarity_score_is_numeric(client):
    response = client.post("/api/chat", json={"question": "How can I check my attendance?"})
    score = response.get_json()["similarity_score"]
    assert isinstance(score, (int, float))
    assert 0 <= score <= 1


def test_faq_dataset_loading(app):
    faqs = app.chatbot.get_faqs()
    assert len(faqs) == 40
    assert len({faq["category"] for faq in faqs}) >= 30


def test_nlp_preprocessing(app):
    text = app.chatbot.preprocess("HOW!!! do I check-my attendance for classes??")
    assert "attendance" in text
    assert "how" not in text


def test_empty_nlp_input(app):
    payload = app.chatbot.find_answer("   !!!   ")
    assert payload["matched"] is False
    assert "question" in payload["answer"].lower()


def test_direct_similarity_match(app):
    payload = app.chatbot.find_answer("Could you tell me when I need to submit a transfer certificate?")
    assert payload["matched"] is True
