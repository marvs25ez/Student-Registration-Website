import pytest
from main1 import app, db, Student

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:' # Use temporary DB for tests
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client
        with app.app_context():
            db.drop_all()

# POSITIVE TEST: Create student
def test_create_student_positive(client):
    response = client.post('/api/students', json={
        'name': 'John Doe', 'email': 'john@test.com',
        'institute': 'IT', 'course': 'CS'
    })
    print("test_create_student_positive:", response.status_code, response.get_json() or response.data.decode('utf-8', errors='replace'))
    assert response.status_code == 201


# NEGATIVE TEST: Create student missing data
def test_create_student_negative(client):
    response = client.post('/api/students', json={'name': 'Incomplete'})
    assert response.status_code == 400

# POSITIVE TEST: Get Student
def test_get_student_positive(client):
    client.post('/api/students', json={'name': 'Test', 'email': 't@t.com', 'institute': 'X', 'course': 'Y'})
    response = client.get('/api/students/1')
    assert response.status_code == 200

# NEGATIVE TEST: Get Non-existent student
def test_get_student_negative(client):
    response = client.get('/api/students/99')
    assert response.status_code == 404