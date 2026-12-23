import pytest
from taskmanagement.models.user import User, UserRole
from taskmanagement.core.security import hash_password

@pytest.fixture
def admin_user(db_session):
    user = User(
        employee_id="EMPTEST001",
        full_name="Test Admin",
        email="testadmin@example.com",
        password_hash=hash_password("TestPassword123!"),
        role=UserRole.ADMIN,
        is_active=True,
        must_change_password=False,
        group_id=None
    )

    db_session.add(user)
    db_session.flush()

    return user

def test_login_with_employee_id(client, admin_user):
    response = client.post(
        "/auth/login",
        json={
            "login_id": admin_user.employee_id,
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"] is not None
    assert data["token_type"] == "bearer"

    assert data["user"]["employee_id"] == admin_user.employee_id
    assert data["user"]["email"] == admin_user.email
    assert data["user"]["role"] == "ADMIN"

def test_login_with_wrong_password(client, admin_user):
    response = client.post(
        "/auth/login",
        json={
            "login_id": admin_user.employee_id,
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == "Invalid login credentials"