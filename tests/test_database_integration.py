import os
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.config import AppConfig
from app.data.database import Database
from app.main import create_app
from app.models.api import ProjectCreate, ProjectPatch, SessionStart, SettingsPatch
from app.services.projects import ProjectService
from app.services.sessions import SessionService
from app.services.settings import SettingsService


pytestmark = pytest.mark.integration


@pytest.fixture
def database():
    if os.getenv("LUXTIME_RUN_INTEGRATION") != "1":
        pytest.skip("set LUXTIME_RUN_INTEGRATION=1 to use the local PostgreSQL container")
    db = Database.from_config(AppConfig.from_environment())
    assert db.ping()
    yield db
    db.close()


def test_health_projects_and_concurrent_session_lifecycle(database):
    config = AppConfig.from_environment()
    with TestClient(create_app(config)) as client:
        assert client.get("/api/health").json() == {
            "status": "healthy",
            "database": "connected",
        }

    suffix = uuid4().hex[:10]
    projects = ProjectService(database)
    sessions = SessionService(database)
    created_ids = []
    try:
        first = projects.create(ProjectCreate(name=f"Integration A {suffix}", code="ITA"))
        created_ids.append(first["id"])
        second = projects.create(ProjectCreate(name=f"Integration B {suffix}", code="ITB"))
        created_ids.append(second["id"])

        renamed = projects.update(first["id"], ProjectPatch(name=f"Renamed A {suffix}"))
        assert renamed["name"] == f"Renamed A {suffix}"
        assert projects.update(first["id"], ProjectPatch(active=False))["active"] is False
        assert projects.update(first["id"], ProjectPatch(active=True))["active"] is True

        base = datetime.now(timezone.utc) - timedelta(hours=4)
        first_session = sessions.start(SessionStart(project_id=first["id"], started_at=base))
        second_session = sessions.start(
            SessionStart(project_id=second["id"], started_at=base + timedelta(hours=1))
        )

        stopped_second = sessions.stop(second_session["id"], at=base + timedelta(hours=2))
        active_ids = {row["id"] for row in sessions.active()}
        assert stopped_second["total_seconds"] == 3600
        assert first_session["id"] in active_ids
        assert second_session["id"] not in active_ids

        paused_first = sessions.pause(first_session["id"], at=base + timedelta(hours=2))
        assert paused_first["status"] == "paused"
        assert paused_first["pause_mode"] == "manual"
        resumed_first = sessions.resume(first_session["id"], at=base + timedelta(hours=2, minutes=30))
        assert resumed_first["pause_mode"] is None
        assert len(resumed_first["segments"]) == 2
        stopped_first = sessions.stop(first_session["id"], at=base + timedelta(hours=3))
        assert stopped_first["total_seconds"] == 2 * 3600 + 30 * 60
        assert stopped_first["concurrent"] is True
    finally:
        for project_id in created_ids:
            database.execute(
                "DELETE FROM luxtime.work_sessions WHERE project_id = %s", (project_id,)
            )
            database.execute("DELETE FROM luxtime.projects WHERE id = %s", (project_id,))


def test_branding_settings_are_persisted(database):
    settings = SettingsService(database)
    original = settings.get()
    try:
        updated = settings.update(
            SettingsPatch(application_name="My Timer", accent_color="#A855F7")
        )
        assert updated["application_name"] == "My Timer"
        assert updated["accent_color"] == "#A855F7"
        assert settings.get()["application_name"] == "My Timer"
    finally:
        settings.update(
            SettingsPatch(
                application_name=original["application_name"],
                accent_color=original["accent_color"],
            )
        )


def test_history_totals_export_and_project_search_come_from_the_api(database):
    config = AppConfig.from_environment()
    suffix = uuid4().hex[:10]
    projects = ProjectService(database)
    sessions = SessionService(database)
    created_ids = []
    try:
        alpha = projects.create(ProjectCreate(name=f"History 100%_{suffix}", code="HA"))
        created_ids.append(alpha["id"])
        beta = projects.create(ProjectCreate(name=f"Other {suffix}", code="HB"))
        created_ids.append(beta["id"])
        now = datetime.now(timezone.utc)
        old = sessions.start(
            SessionStart(project_id=alpha["id"], started_at=now - timedelta(days=400))
        )
        sessions.stop(old["id"], at=now - timedelta(days=400) + timedelta(minutes=30))
        recent = sessions.start(
            SessionStart(project_id=alpha["id"], started_at=now - timedelta(minutes=50))
        )
        sessions.stop(recent["id"], at=now - timedelta(minutes=20))
        running = sessions.start(SessionStart(project_id=beta["id"], started_at=now))
        projects.update(beta["id"], ProjectPatch(active=False))

        with TestClient(create_app(config)) as client:
            everything = client.get("/api/history", params={"period": "all", "tz": "UTC"}).json()
            ids = [row["id"] for row in everything["sessions"]]
            assert str(old["id"]) in ids and str(recent["id"]) in ids
            assert str(running["id"]) not in ids
            assert everything["session_count"] == len(ids)
            assert everything["total_seconds"] == sum(r["total_seconds"] for r in everything["sessions"])
            mine = {row["id"]: row for row in everything["sessions"]}
            rate = Decimal(mine[str(recent["id"])]["hourly_rate"])
            assert Decimal(mine[str(recent["id"])]["value"]) == (rate / 2).quantize(Decimal("0.01"))

            this_month = client.get("/api/history", params={"period": "month", "tz": "UTC"}).json()
            month_ids = {row["id"] for row in this_month["sessions"]}
            assert str(old["id"]) not in month_ids
            assert this_month["range_start"].startswith(now.strftime("%Y-%m-01T00:00:00"))

            refused = client.get("/api/history", params={"tz": "Mars/Olympus"})
            assert refused.status_code == 400
            assert client.get("/api/history", params={"period": "year"}).status_code == 422

            export = client.get("/api/history/export", params={"period": "all", "tz": "UTC"})
            assert export.status_code == 200
            assert export.headers["content-type"].startswith("text/csv")
            assert 'filename="luxtime-all.csv"' in export.headers["content-disposition"]
            assert f'"History 100%_{suffix}"' in export.text

            found = client.get("/api/projects", params={"search": f"100%_{suffix.upper()}"}).json()
            assert [p["id"] for p in found] == [str(alpha["id"])]
            assert client.get("/api/projects", params={"search": f"100x_{suffix}"}).json() == []
            active = client.get("/api/projects", params={"search": suffix, "active": "true"}).json()
            assert [p["id"] for p in active] == [str(alpha["id"])]
        sessions.stop(running["id"], at=now + timedelta(minutes=1))
    finally:
        for project_id in created_ids:
            database.execute(
                "DELETE FROM luxtime.work_sessions WHERE project_id = %s", (project_id,)
            )
            database.execute("DELETE FROM luxtime.projects WHERE id = %s", (project_id,))
