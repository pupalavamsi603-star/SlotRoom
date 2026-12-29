from fastapi.testclient import TestClient

from app.database import Database
from app.main import create_app, load_sample
from app.models import AcademicData, Session
from app.solver.generation import generate_timetable
from app.solver.validator import validate_timetable

SUCCESS = {"OPTIMAL", "FEASIBLE"}


def test_generation_validates_and_survives_restart(tmp_path):
    database = Database(tmp_path / "app.sqlite3")
    with TestClient(create_app(database)) as client:
        workspace = client.post("/api/dataset/sample").json()
        assert len(workspace["dataset"]["departments"]) == 2
        assert workspace["timetable"] is None
        response = client.post("/api/timetables/generate")
        assert response.status_code == 200, response.text
        result = response.json()
        assert result["status"] in SUCCESS
        report = result["validation"]
        assert report["violation_count"] == 0
        assert report["scheduled_sessions"] == report["required_sessions"] == 48
        assert report["weekly_sessions_met"] == report["weekly_requirements"] == 20
        sessions = [Session.model_validate(item) for item in result["sessions"]]
        assert any(len(session.period_ids) == 2 for session in sessions)
        invalid = validate_timetable(load_sample(), sessions + [sessions[0]])
        assert not invalid["valid"]
        for resource in ("faculty", "batch", "room"):
            assert any(f"{resource} " in message and "overlaps" in message for message in invalid["violations"])
    with TestClient(create_app(database)) as client:
        persisted = client.get("/api/workspace").json()["timetable"]
        assert persisted["id"] == result["id"]
        assert persisted["sessions"] == result["sessions"]


def test_infeasible_and_invalid_inputs(tmp_path):
    database = Database(tmp_path / "app.sqlite3")
    with TestClient(create_app(database)) as client:
        payload = load_sample().model_dump()
        payload["faculty"][0]["subject_ids"].append("missing-subject")
        assert client.put("/api/dataset", json=payload).status_code == 422
        assert client.get("/api/workspace").json()["dataset"] == load_sample().model_dump()

        payload = load_sample().model_dump()
        payload["rooms"] = [room for room in payload["rooms"] if room["kind"] != "lab"]
        assert client.put("/api/dataset", json=payload).status_code == 200
        response = client.post("/api/timetables/generate")
        assert response.status_code == 200
        assert response.json()["status"] == "INFEASIBLE"
        assert response.json()["validation"] is None
        assert client.get("/api/workspace").json()["timetable"] is None
    with TestClient(create_app(database)) as client:
        assert client.get("/api/workspace").json()["dataset"] == payload


def test_lab_cannot_span_a_break_or_unavailable_period():
    payload = load_sample().model_dump()
    payload["requirements"] = [{"batch_id": "cs-a", "subject_id": "DL", "sessions": 1}]
    payload["days"] = payload["days"][:1]
    for teacher in payload["faculty"]:
        teacher["availability"] = [{"day_id": "mon", "period_id": period} for period in ["p3", "p4"]]
    data = AcademicData.model_validate(payload)
    result = generate_timetable(data)
    assert result["status"] == "INFEASIBLE"
    session = Session(batch_id="cs-a", subject_id="DL", faculty_id="nair", room_id="CL1",
                      day_id="mon", period_ids=["p3", "p4"])
    assert any("nonconsecutive" in item for item in validate_timetable(data, [session])["violations"])
    session.period_ids = ["p4", "p5"]
    assert any("unavailable" in item for item in validate_timetable(data, [session])["violations"])
    payload["faculty"][0]["availability"] = [
        {"day_id": "mon", "period_id": period} for period in ["p4", "p5"]
    ]
    result = generate_timetable(AcademicData.model_validate(payload))
    assert result["status"] == "OPTIMAL"
    assert result["validation"]["valid"]
    assert result["sessions"][0]["period_ids"] == ["p4", "p5"]


def test_timeout_is_unknown():
    result = generate_timetable(load_sample(), time_limit=0)
    assert result["status"] == "UNKNOWN"
    assert result["sessions"] == []
    assert result["validation"] is None
