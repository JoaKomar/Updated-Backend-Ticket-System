from app.database.database import get_db
from app.models.tickets_models import Tickets
from app.database.database import Session
from sqlalchemy import or_, func
from app.exceptions.exceptions import TicketNotFound, CommentNotFound
from datetime import datetime, timezone
from app.models.comments_models import Comments
from app.models.users_models import Users
from app.schemas.tickets_schemas import TicketStatus


def get_ticket_or_404(db: Session,ticket_id: int,user: Users)-> Tickets:

    founded = db.query(Tickets).filter(Tickets.id == ticket_id).first()

    if founded is None:
        raise TicketNotFound

    if user.role != "admin" and founded.user_id != user.id:
        raise TicketNotFound

    if founded.deleted == True and not user.role == "admin":
        raise TicketNotFound
    
    return founded

    
def list_tickets(db: Session,user: Users,title: str | None = None, offset: int = 0, limit: int = 20) -> list[Tickets]:
    query = db.query(Tickets)

    if user.role != "admin":
        query = query.filter(Tickets.deleted.is_(False))
        query = query.filter(Tickets.user_id == user.id)

    if title:
        query = query.filter(Tickets.title.ilike(f"%{title}%"))
    
    return query.order_by(Tickets.id).offset(offset).limit(limit).all()


def today_datetime():
    return datetime.now(timezone.utc).replace(microsecond=0)



def search_comment(db: Session,comment_id:int,user: Users) -> Comments:
    founded = db.query(Comments).filter(Comments.id == comment_id).first()

    if founded is None:
            raise CommentNotFound
    
    if user.role != "admin" and founded.user_id != user.id:
        raise CommentNotFound
    
    if founded.deleted == True and not user.role == "admin":
        raise CommentNotFound
        
    return founded

def repeat_password(password, password_2):
    if password != password_2:
          return False
    return True

def update_ticket_status(db: Session,ticket_id: int,new_status:TicketStatus,admin: Users):
    founded_ticket = get_ticket_or_404(db,ticket_id,admin)

    founded_ticket.status = new_status.status

    db.commit()
    db.refresh(founded_ticket)

    return founded_ticket