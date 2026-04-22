from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

# Существующие пользователи
users = [
    {
        'id': 1,
        'name': 'Ivan Ivanov',
        'email': 'i.i.ivanov@mail.com',
    },
    {
        'id': 2,
        'name': 'Petr Petrov',
        'email': 'p.p.petrov@mail.com',
    }
]

def test_get_existed_user():
    """Получение существующего пользователя"""
    response = client.get("/api/v1/user", params={'email': users[0]['email']})
    assert response.status_code == 200
    assert response.json() == users[0]


def test_get_unexisted_user():
    """Получение несуществующего пользователя -> 404"""
    response = client.get("/api/v1/user", params={'email': 'notexists@mail.com'})
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_create_user_with_valid_email():
    """Создание пользователя с уникальной почтой -> 201"""
    new_user = {
        "name": "New User",
        "email": "new@mail.com"
    }
    response = client.post("/api/v1/user", json=new_user)
    assert response.status_code == 201
    # Проверяем, что вернулся id
    assert isinstance(response.json(), int)


def test_create_user_with_invalid_email():
    """Создание пользователя с почтой, которую использует другой пользователь -> 409"""
    # Берём email существующего пользователя
    existing_email = users[0]['email']
    
    response = client.post("/api/v1/user", json={
        "name": "Duplicate",
        "email": existing_email
    })
    assert response.status_code == 409
    assert response.json()["detail"] == "User with this email already exists"


def test_delete_user():
    """Удаление пользователя -> 204"""
    # Сначала создаём пользователя для удаления
    user_to_delete = {
        "name": "To Delete",
        "email": "delete@mail.com"
    }
    create_response = client.post("/api/v1/user", json=user_to_delete)
    assert create_response.status_code == 201
    
    # Теперь удаляем его
    delete_response = client.delete("/api/v1/user", params={'email': 'delete@mail.com'})
    assert delete_response.status_code == 204
    
    # Проверяем, что пользователь действительно удалён
    get_response = client.get("/api/v1/user", params={'email': 'delete@mail.com'})
    assert get_response.status_code == 404
