from fastapi import FastAPI

from database import engine, Base

import models

from routers import auth, guests, rooms, bookings, employees, services

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth.router)
app.include_router(guests.router)
app.include_router(rooms.router)
app.include_router(bookings.router)
app.include_router(employees.router)
app.include_router(services.router)