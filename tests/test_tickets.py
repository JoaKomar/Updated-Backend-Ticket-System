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
        response = client.post("/tickets/create",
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

def test_invalid_view_tickets(user_auth_header):
    response = client.get(f"/tickets",
                          params={"title" : "random-title"},
                          headers=user_auth_header)

    assert response.status_code == 404



def test_update_ticket(user_auth_header,create_ticket):

    response = client.put(f"/tickets/{create_ticket.id}",
                          headers=user_auth_header,
                          json={"title" : "updating",
                                "description" : "updating for example",
                                "status" : "pending"})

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