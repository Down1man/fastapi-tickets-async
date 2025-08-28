from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.deps import get_current_user
from app.db import models
from app.schemas.ticket import TicketCreate, TicketUpdate, TicketPublic
from app.db.session import get_session

router = APIRouter()

@router.post("/", response_model=TicketPublic, status_code=201)
async def create_ticket(ticket_in: TicketCreate, current_user: models.User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    ticket = models.Ticket(title=ticket_in.title, description=ticket_in.description, owner_id=current_user.id)
    session.add(ticket)
    await session.commit()
    await session.refresh(ticket)
    return ticket

@router.get("/", response_model=list[TicketPublic])
async def list_tickets(current_user: models.User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    res = await session.execute(select(models.Ticket).where(models.Ticket.owner_id == current_user.id))
    tickets = res.scalars().all()
    return list(tickets)

@router.get("/{ticket_id}", response_model=TicketPublic)
async def get_ticket(ticket_id: int, current_user: models.User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    res = await session.execute(select(models.Ticket).where(models.Ticket.id == ticket_id, models.Ticket.owner_id == current_user.id))
    ticket = res.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@router.patch("/{ticket_id}", response_model=TicketPublic)
async def update_ticket(ticket_id: int, ticket_in: TicketUpdate, current_user: models.User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    res = await session.execute(select(models.Ticket).where(models.Ticket.id == ticket_id, models.Ticket.owner_id == current_user.id))
    ticket = res.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if ticket_in.title is not None:
        ticket.title = ticket_in.title
    if ticket_in.description is not None:
        ticket.description = ticket_in.description
    if ticket_in.status is not None:
        ticket.status = ticket_in.status

    await session.commit()
    await session.refresh(ticket)
    return ticket

@router.delete("/{ticket_id}", status_code=204)
async def delete_ticket(ticket_id: int, current_user: models.User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    res = await session.execute(select(models.Ticket).where(models.Ticket.id == ticket_id, models.Ticket.owner_id == current_user.id))
    ticket = res.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    await session.delete(ticket)
    await session.commit()
