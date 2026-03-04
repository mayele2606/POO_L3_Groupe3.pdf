from fastapi import FastAPI, Request, Depends
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from datetime import date
import os
from pathlib import Path

# base directory for this module (app folder) – use absolute paths so working
# directory does not affect where templates/static are looked up
BASE_DIR = Path(__file__).resolve().parent

from .database import engine, Base, SessionLocal
from .api import rooms, clients, reservations, availability
from . import models

# Créer les tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Système de Réservation d'Hôtel", version="1.0.0")

# Montage des fichiers statiques – compute path relative to this file
app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static",
)

# Templates (also relative to module path)
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Inclusion des routeurs API
app.include_router(rooms.router)
app.include_router(clients.router)
app.include_router(reservations.router)
app.include_router(availability.router)

# Routes pour les pages HTML
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/rooms", response_class=HTMLResponse)
async def rooms_page(request: Request):
    return templates.TemplateResponse("rooms.html", {"request": request})

@app.get("/clients", response_class=HTMLResponse)
async def clients_page(request: Request):
    return templates.TemplateResponse("clients.html", {"request": request})

@app.get("/reservations", response_class=HTMLResponse)
async def reservations_page(request: Request):
    return templates.TemplateResponse("reservations.html", {"request": request})

@app.get("/availability", response_class=HTMLResponse)
async def availability_page(request: Request):
    return templates.TemplateResponse("availability.html", {"request": request})

# Endpoint pour les statistiques
@app.get("/api/stats")
def get_stats(db: Session = Depends(rooms.get_db)):
    total_rooms = db.query(models.Room).count()
    total_clients = db.query(models.Client).count()
    active_reservations = db.query(models.Reservation).filter(
        models.Reservation.status == "confirmed",
        models.Reservation.check_out >= date.today()
    ).count()
    total_revenue = db.query(models.Reservation).filter(
        models.Reservation.status == "confirmed"
    ).with_entities(models.Reservation.total_price).all()
    revenue_sum = sum([r[0] for r in total_revenue if r[0]])
    
    return {
        "total_rooms": total_rooms,
        "total_clients": total_clients,
        "active_reservations": active_reservations,
        "total_revenue": revenue_sum
    }