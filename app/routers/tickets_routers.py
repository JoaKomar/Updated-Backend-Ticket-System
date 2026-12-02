from fastapi import APIRouter, HTTPException, Depends
from app.auth.jwt import get_current_user, get_current_admin
from app.database.database import get_db, Session
from app.models.users_models import Users
from app.models.tickets_models import Tickets
from app.schemas.tickets_schemas import TicketUser, TicketStatus
from app.schemas.users_schemas import Profile
from app.exceptions.exceptions import TicketNotFound
from app.services.services import list_tickets,get_ticket_or_404, today_datetime, update_ticket_status

from datetime import datetime, timezone

router = APIRouter(prefix="/tickets")



@router.get("/me", response_model=Profile)
def user_profile(user: Users = Depends(get_current_user)):

    return user
    

@router.post("/")
def create_ticket(ticket: TicketUser,
 user: Users = Depends(get_current_user),
 db: Session = Depends(get_db)):

    new_ticket = Tickets(title=ticket.title,
                         description=ticket.description,
                         user_id=user.id)

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return {"ID" : new_ticket.id,
    "created_ticket" : new_ticket.title,
            "from" : user.name,
            "date" : new_ticket.date}

@router.get("/")
def view_tickets(title: str | None = None,
                      offset: int | None = None,
                      limit: int | None = None,
                       user: Users = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    
   founded_ticket = list_tickets(db,user,title,offset,limit)

   if not founded_ticket:
       return []
    
   return founded_ticket

@router.get("/{ticket_id}")
def view_ticket(ticket_id:int,
                      db: Session = Depends(get_db),
                      user: Users = Depends(get_current_user)):

    
    founded_ticket = get_ticket_or_404(db, ticket_id,user)

    return founded_ticket




@router.put("/{ticket_id}")
def update_ticket(ticket_id: int,
                        ticket: TicketUser,
                        user: Users = Depends(get_current_user),
                        db: Session = Depends(get_db)):

    founded_ticket = get_ticket_or_404(db,ticket_id,user)

    founded_ticket.title = ticket.title
    founded_ticket.description = ticket.description

    db.commit()
    db.refresh(founded_ticket)

    return {"content" : "your ticket has been successfully updated"} 




@router.patch("/status/{ticket_id}")
def update_status_ticket(ticket_id: int,
                        ticket: TicketStatus,
                        admin: Users = Depends(get_current_admin),
                        db: Session = Depends(get_db)):

    return update_ticket_status(db,ticket_id,ticket,admin)
    



    

@router.delete("/{ticket_id}")
def delete_ticket(ticket_id: int,
                        admin: Users = Depends(get_current_admin),
                        db: Session = Depends(get_db)):

    ticket = get_ticket_or_404(db,ticket_id,admin)

    ticket.deleted = True

    db.commit()
    db.refresh(ticket)

    return {"detail" : "the ticket has been successfully deleted"}

