import pytest
from fastapi.testclient import TestClient
from app.main import app
from tests.test_auth import db, user, user_auth_header, admin_auth_header,admin,Users
from app.models.tickets_models import Tickets


client = TestClient(app)

@pytest.fixture
def create_ticket(user,db):

    new_ticket = Tickets(title="test",
                         description="testing for example",
                         status="pending",
                         user_id=user.id)
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    try:
        yield new_ticket
    finally:
        db.delete(new_ticket)
        db.commit()


def test_view_ticket(user_auth_header):
    response = client.get("/tickets/me",
                          headers=user_auth_header)

    assert response.status_code == 200


def test_create_ticket(db,user_auth_header):
    ticket = None

    try:    
        response = client.post("/tickets",
                               headers=user_auth_header,
                               json={"title" : "test",
                                     "description" : "testing for example",
                                     "status" : "pending"})

        assert response.status_code == 200

        ticket_id = response.json()["ID"]

        assert response.json()["ID"] > 0 

        ticket = db.query(Tickets).filter(Tickets.id == ticket_id).first()

        assert ticket is not None
        
    
    finally:
        if ticket is not None:
            db.delete(ticket)
            db.commit()

def test_invalid_view_ticket(user_auth_header,create_ticket):
    response = client.get(f"/tickets/{-1}",
                          headers=user_auth_header)

    assert response.status_code == 404


def test_view_tickets(user_auth_header,create_ticket):

    response = client.get(f"/tickets",
                          params={"title" : "test",
                                  "offset" : 0,
                                  "limit" : 30},
                          headers=user_auth_header)

    assert response.status_code == 200
    items = response.json()
    assert any(item["title"] == "test" and item["id"] == create_ticket.id for item in items)


def test_invalid_view_tickets(user_auth_header):
    response = client.get(f"/tickets",
                          params={"title" : "random-title"},
                          headers=user_auth_header)

    assert response.json() == []



def test_update_ticket(user_auth_header,create_ticket):

    response = client.put(f"/tickets/{create_ticket.id}",
                          headers=user_auth_header,
                          json={"title" : "updating",
                                "description" : "updating for example"})

    assert response.status_code == 200
    assert len(response.json()) > 0



def test_delete_ticket(create_ticket,admin_auth_header):
    response = client.delete(f"/tickets/{create_ticket.id}",
                             headers=admin_auth_header)

    assert response.status_code == 200

def test_delete_view_ticket(db,create_ticket,user_auth_header):
    create_ticket.deleted = True
    db.commit()
    db.refresh(create_ticket)

    response = client.get(f"/tickets/{create_ticket.id}",
                          headers=user_auth_header)

    assert response.status_code == 404


def test_delete_update_ticket(db,create_ticket,user_auth_header):
    create_ticket.deleted = True
    db.commit()
    db.refresh(create_ticket)

    response = client.put(f"/tickets/{create_ticket.id}",
                          json={"title" : "new_title",
                                "description" : "new_description_for_deleted_ticket"},
                          headers=user_auth_header)

    assert response.status_code == 404


def test_patch_status_ticket(create_ticket,admin_auth_header):
    response = client.patch(f"/tickets/status/{create_ticket.id}",
                            json={"status" :"completed"},
                            headers=admin_auth_header)

    assert response.status_code == 200

def test_patch_invalid_status_code(create_ticket,admin_auth_header):
    response = client.patch(f"/tickets/status/{create_ticket.id}",
                            json={"status" :"cooompleted"},
                            headers=admin_auth_header)

    assert response.status_code == 422

def test_patch_invalid_status_code_admin(create_ticket,user_auth_header):
    response = client.patch(f"/tickets/status/{create_ticket.id}",
                            json={"status" :"completed"},
                            headers=user_auth_header)

    assert response.status_code == 403


def test_patch_invalid_status_code_id(admin_auth_header):
    response = client.patch(f"/tickets/status/{-1}",
                            json={"status" :"completed"},
                            headers=admin_auth_header)

    assert response.status_code == 404

    def test_list_deleted_ticket_admin(db,create_ticket,admin_auth_header):
        create_ticket.deleted = True
        db.commit()
        db.refresh(create_ticket)

        response = client.get("/tickets",
                            params={"title" : "test",
                                    "offset" : 0,
                                    "limit" : 30},
                            headers=admin_auth_header)


        assert response.status_code == 200
        items = response.json()
        assert any(item["id"] == create_ticket.id and item["deleted"] is True for item in items)


def test_list_deleted_ticket_user(db,create_ticket,user_auth_header):
    create_ticket.deleted = True
    db.commit()
    db.refresh(create_ticket)

    response = client.get("/tickets?title=test&offset=0&limit=30",
                          headers=user_auth_header)
    
    assert response.json() == []

