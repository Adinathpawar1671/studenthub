import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.seed import seed_database

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    seed_database()

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_public_spaces():
    response = client.get("/api/spaces")
    assert response.status_code == 200
    spaces = response.json()
    assert len(spaces) >= 9
    names = [s["name"] for s in spaces]
    assert "Computer Science & IT Department" in names
    assert "Autonomous College Notices" in names

def test_public_space_notices():
    # Find Computer Science & IT Department ID
    spaces = client.get("/api/spaces").json()
    cse_space = next(s for s in spaces if s["name"] == "Computer Science & IT Department")

    response = client.get(f"/api/spaces/{cse_space['id']}/notices")
    assert response.status_code == 200
    notices = response.json()
    assert len(notices) > 0
    # Verify important notices come first
    assert notices[0]["is_important"] is True

def test_public_notice_search():
    response = client.get("/api/notices/search?q=exam")
    assert response.status_code == 200
    results = response.json()
    assert len(results) > 0
    assert "exam" in results[0]["title"].lower() or "exam" in results[0]["description"].lower()

def test_manager_login_and_create_notice():
    # 1. Login as CSE manager
    login_resp = client.post("/api/auth/login", json={"username": "cse_manager", "password": "manager123"})
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create notice
    new_notice = {
        "title": "Automated Test Notice",
        "description": "Notice created via pytest suit.",
        "category": "ACADEMIC",
        "is_important": True
    }
    create_resp = client.post("/api/manager/notices", json=new_notice, headers=headers)
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["title"] == "Automated Test Notice"
    assert created["is_important"] is True

def test_space_manager_forbidden_cross_space_action():
    # 1. Login as CSE manager
    login_resp = client.post("/api/auth/login", json={"username": "cse_manager", "password": "manager123"})
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Find a notice belonging to Physics & Electronics Department
    spaces = client.get("/api/spaces").json()
    other_space = next(s for s in spaces if s["name"] == "Physics & Electronics Department")
    other_notices = client.get(f"/api/spaces/{other_space['id']}/notices").json()
    assert len(other_notices) > 0
    target_notice_id = other_notices[0]["id"]

    # 3. Attempt to delete Mechanical notice with CSE manager token -> MUST RETURN 403 Forbidden
    delete_resp = client.delete(f"/api/manager/notices/{target_notice_id}", headers=headers)
    assert delete_resp.status_code == 403
    assert "Forbidden" in delete_resp.json()["detail"]

def test_super_admin_override():
    # 1. Login as Super Admin
    login_resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert login_resp.status_code == 200
    admin_token = login_resp.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 2. Admin gets all notices
    notices_resp = client.get("/api/admin/notices", headers=admin_headers)
    assert notices_resp.status_code == 200
    all_notices = notices_resp.json()
    target_id = all_notices[0]["id"]

    # 3. Admin hides notice
    hide_resp = client.put(f"/api/admin/notices/{target_id}", json={"is_hidden": True}, headers=admin_headers)
    assert hide_resp.status_code == 200
    assert hide_resp.json()["is_hidden"] is True

def test_admin_create_notice_and_stats():
    # 1. Login as Super Admin
    login_resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert login_resp.status_code == 200
    admin_token = login_resp.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 2. Check stats before
    stats_before = client.get("/api/admin/stats", headers=admin_headers).json()
    initial_count = stats_before["notices"]["total"]

    # 3. Post notice as Admin to CSE space
    spaces = client.get("/api/spaces").json()
    target_space = spaces[0]

    notice_payload = {
        "title": "Admin Special Announcement",
        "description": "Posted directly by Super Admin.",
        "category": "GENERAL",
        "is_important": True,
        "space_id": target_space["id"]
    }
    create_resp = client.post("/api/manager/notices", json=notice_payload, headers=admin_headers)
    assert create_resp.status_code == 201
    created_notice = create_resp.json()
    assert created_notice["title"] == "Admin Special Announcement"
    assert created_notice["space_id"] == target_space["id"]

    # 4. Check stats after - total count MUST increment
    stats_after = client.get("/api/admin/stats", headers=admin_headers).json()
    assert stats_after["notices"]["total"] == initial_count + 1

    # 5. Check admin me stats
    me_resp = client.get("/api/manager/me", headers=admin_headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["stats"]["total_notices"] >= stats_after["notices"]["total"]
