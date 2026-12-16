
def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


def test_register_student_user(client):
    response = client.post(
        "/register",
        json={
            "email": "pytest_user@example.com",
            "password": "Test12345"
        }
    )

    assert response.status_code == 200
    assert response.json()["email"] == "pytest_user@example.com"
    assert response.json()["role"] == "student"
    assert "id" in response.json()
    assert "hashed_password" not in response.json()

def test_login_user(client):

    # First register the user
    client.post(
        "/register",
        json={
            "email": "login_test@example.com",
            "password": "Test12345"
        }
    )

    # Then login
    response = client.post(
        "/login",
        data={
            "username": "login_test@example.com",
            "password": "Test12345"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client):

    # First register the user
    client.post(
        "/register",
        json={
            "email": "wrong_password@example.com",
            "password": "Test12345"
        }
    )

    # Try incorrect password
    response = client.post(
        "/login",
        data={
            "username": "wrong_password@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


# Admin can create a student
def test_admin_can_create_student(client, admin_token):

    response = client.post(
        "/students/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Admin Test Student",
            "age": 20,
            "course": "AI"
        }
    )

    assert response.status_code == 200


# Student cannot create a student
def test_student_cannot_create_student(client, student_token):

    response = client.post(
        "/students/",
        headers={
            "Authorization": f"Bearer {student_token}"
        },
        json={
            "name": "Unauthorized Student",
            "age": 21,
            "course": "ML"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"


# Unauthenticated user cannot create a student
def test_unauthenticated_cannot_create_student(client):

    response = client.post(
        "/students/",
        json={
            "name": "Guest Student",
            "age": 22,
            "course": "Python"
        }
    )

    assert response.status_code == 401


def test_admin_can_update_student(client, admin_token):

    # First create a student
    create_response = client.post(
        "/students/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Original Student",
            "age": 20,
            "course": "Python"
        }
    )

    student_id = create_response.json()["student"]["id"]

    # Now update the student
    response = client.put(
        f"/students/{student_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Updated Student",
            "age": 21,
            "course": "Machine Learning"
        }
    )

    assert response.status_code == 200


def test_student_cannot_update_student(client, admin_token, student_token):

    # Admin creates a student first
    create_response = client.post(
        "/students/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Test Student",
            "age": 20,
            "course": "Python"
        }
    )

    student_id = create_response.json()["student"]["id"]

    # Normal student tries to update it
    response = client.put(
        f"/students/{student_id}",
        headers={
            "Authorization": f"Bearer {student_token}"
        },
        json={
            "name": "Unauthorized Update",
            "age": 22,
            "course": "AI"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"


def test_admin_can_delete_student(client, admin_token):

    # Admin creates a student
    create_response = client.post(
        "/students/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Student To Delete",
            "age": 20,
            "course": "Python"
        }
    )

    student_id = create_response.json()["student"]["id"]

    # Admin deletes the student
    response = client.delete(
        f"/students/{student_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    assert response.status_code == 200


def test_student_cannot_delete_student(client, admin_token, student_token):

    # Admin creates a student
    create_response = client.post(
        "/students/",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "name": "Protected Student",
            "age": 20,
            "course": "Python"
        }
    )

    student_id = create_response.json()["student"]["id"]

    # Normal student tries to delete it
    response = client.delete(
        f"/students/{student_id}",
        headers={
            "Authorization": f"Bearer {student_token}"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"


def test_admin_can_access_dashboard(client, admin_token):

    response = client.get(
        "/admin/dashboard",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    assert response.status_code == 200

def test_student_cannot_access_dashboard(client, student_token):

    response = client.get(
        "/admin/dashboard",
        headers={
            "Authorization": f"Bearer {student_token}"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"


def test_register_invalid_email(client):

    response = client.post(
        "/register",
        json={
            "email": "navtesh123",
            "password": "Test12345"
        }
    )

    assert response.status_code == 422

def test_register_password_without_uppercase(client):
    response = client.post(
        "/register",
        json={"email": "test1@example.com", "password": "test12345"}
    )
    assert response.status_code == 422


def test_register_password_without_lowercase(client):
    response = client.post(
        "/register",
        json={"email": "test2@example.com", "password": "TEST12345"}
    )
    assert response.status_code == 422


def test_register_password_without_number(client):
    response = client.post(
        "/register",
        json={"email": "test3@example.com", "password": "TestPassword"}
    )
    assert response.status_code == 422


def test_register_password_too_short(client):
    response = client.post(
        "/register",
        json={"email": "test4@example.com", "password": "Test12"}
    )
    assert response.status_code == 422

def test_students_pagination(client, admin_token):

    headers = {
        "Authorization": f"Bearer {admin_token}"
    }

    # Create 6 students
    for i in range(6):
        client.post(
            "/students/",
            json={
                "name": f"Student {i}",
                "age": 20,
                "course": "AI"
            },
            headers=headers
        )

    # First page: maximum 5 students
    response1 = client.get(
        "/students/?skip=0&limit=5",
        headers=headers
    )

    assert response1.status_code == 200
    assert len(response1.json()) == 5

    # Second page: remaining student
    response2 = client.get(
        "/students/?skip=5&limit=5",
        headers=headers
    )

    assert response2.status_code == 200
    assert len(response2.json()) == 1    