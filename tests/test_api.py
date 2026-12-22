import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def upload(client, name, content):
    return client.post("/analyze", files={"file": (name, content)})


def test_analysis_works_without_an_ai_key(client):
    res = upload(client, "a.csv", b"a,b\n1,x\n2,y\n")
    assert res.status_code == 200
    assert res.json()["quality_score"] == 100
    assert "GROQ_API_KEY" in res.json()["ai_notice"]
    assert client.get("/history").json()[0]["filename"] == "a.csv"


@pytest.mark.parametrize("name, content", [("a.txt", b"hi"), ("empty.csv", b""), ("headers.csv", b"a,b\n"), ("bad.xlsx", b"no")])
def test_bad_files_get_a_clear_400(client, name, content):
    assert upload(client, name, content).status_code == 400


def test_questions_without_a_key_return_503(client):
    assert client.post("/query", json={"question": "?", "analysis": {}}).status_code == 503


@pytest.mark.parametrize("kind, magic", [("pdf", b"%PDF"), ("excel", b"PK")])
def test_reports_are_returned_as_files(client, kind, magic):
    analysis = upload(client, "a.csv", b"city,price\nPune,1\n,2\n").json()
    analysis["ai_suggestions"] = "Fill gaps \u2013 check \u20b9 prices \U0001f600"  # not in the PDF font
    res = client.post("/report", json={"analysis": analysis, "type": kind})
    assert res.status_code == 200 and res.content.startswith(magic)
