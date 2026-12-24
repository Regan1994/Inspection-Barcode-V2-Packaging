from app.db import get_db
from app.services import create_inspection_worker, create_model, create_order


PORTAL_PATH = "/api/portal/v1/active-work"


def create_started_order(app, order_no="PORTAL-001", machine_serial="PORTAL-M01", worker_name="入口測試員"):
    with app.app_context():
        model_id = create_model(f"MODEL-{order_no}", f"M{order_no[-3:]}")
        worker_id = create_inspection_worker(f"E{order_no[-3:]}", worker_name)
        order_id = create_order(order_no, model_id, machine_serial)
        get_db().execute(
            """
            UPDATE inspection_order
            SET status='started', worker_id=?, worker_name_snapshot=?,
                worker_no_snapshot=?, started_at='2026-12-23T01:00:00+00:00',
                updated_at='2026-12-23T01:00:00+00:00'
            WHERE id=?
            """,
            (worker_id, worker_name, f"E{order_no[-3:]}", order_id),
        )
        get_db().commit()
        return order_id


def portal_get(client, key="portal-test-key"):
    return client.get(PORTAL_PATH, headers={"Authorization": f"Bearer {key}"})


def test_portal_active_work_requires_configured_valid_bearer_key(client, app):
    app.config["PORTAL_API_KEY"] = "portal-test-key"
    assert client.get(PORTAL_PATH).status_code == 401
    assert portal_get(client, "wrong-key").status_code == 401

    response = portal_get(client)
    assert response.status_code == 200
    assert response.json["items"] == []
    assert response.headers["Cache-Control"] == "no-store"
    assert response.json["updated_at"].endswith("+00:00")

    app.config["PORTAL_API_KEY"] = ""
    assert portal_get(client).status_code == 401


def test_portal_active_work_returns_only_unpaused_started_inspection_work(client, app):
    app.config["PORTAL_API_KEY"] = "portal-test-key"
    visible_id = create_started_order(app, "PORTAL-001", "PORTAL-M01", "王小明")
    paused_id = create_started_order(app, "PORTAL-002", "PORTAL-M02", "李小華")
    completed_id = create_started_order(app, "PORTAL-003", "PORTAL-M03", "陳小安")

    with app.app_context():
        db = get_db()
        db.execute("UPDATE inspection_model_master SET model_name=? WHERE id=(SELECT model_id FROM inspection_order WHERE id=?)", ("CHANGED-MODEL", visible_id))
        db.execute(
            "INSERT INTO inspection_material_pause(order_id, paused_at, resumed_at) VALUES(?,?,NULL)",
            (paused_id, "2026-12-23T01:05:00+00:00"),
        )
        db.execute("UPDATE inspection_order SET status='completed' WHERE id=?", (completed_id,))
        db.execute(
            "INSERT INTO inspection_manual_pause(order_id, paused_at, resumed_at) VALUES(?,?,?)",
            (visible_id, "2026-12-23T01:10:00+00:00", "2026-12-23T01:15:00+00:00"),
        )
        db.commit()

    response = portal_get(client)
    assert response.status_code == 200
    assert response.json["items"] == [{
        "person": "王小明",
        "machine": "PORTAL-M01",
        "model": "MODEL-PORTAL-001",
        "started_at": "2026-12-23T01:00:00+00:00",
        "paused_seconds": 300,
    }]
