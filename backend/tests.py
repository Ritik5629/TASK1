import json
import pytest
from app import app, db, Comment


@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client


def test_crud_comments(client):
    rv = client.post('/tasks/1/comments', json={'author': 'A', 'body': 'hello'})
    assert rv.status_code == 201

    data = rv.get_json()
    cid = data['id']

    rv = client.get('/tasks/1/comments')
    assert rv.status_code == 200
    arr = rv.get_json()
    assert len(arr) == 1

    rv = client.put(f'/tasks/1/comments/{cid}', json={'body': 'edited'})
    assert rv.status_code == 200
    data = rv.get_json()
    assert data['body'] == 'edited'

    rv = client.delete(f'/tasks/1/comments/{cid}')
    assert rv.status_code == 204

    rv = client.get('/tasks/1/comments')
    assert rv.get_json() == []


def test_bad_requests(client):
    rv = client.post('/tasks/2/comments', json={'author': '', 'body': ''})
    assert rv.status_code == 400

    rv = client.put('/tasks/2/comments/999', json={'body': 'x'})
    assert rv.status_code == 404

    rv = client.delete('/tasks/2/comments/999')
    assert rv.status_code == 404
