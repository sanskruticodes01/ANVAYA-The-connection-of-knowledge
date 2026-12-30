from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy import  delete, select, text
from backend.database import engine, get_db
from backend.models import Event, EventPerson, Person, Place
from backend.schemas import  EventCreate , PersonCreate , PlaceCreate

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/health/db")
def health_db():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"database": "connected"}

@app.put("/people/{person_id}")
def update_person(person_id: int, person: PersonCreate, db: Session = Depends(get_db)):
    existing = db.get(Person, person_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Person not found")
    existing.name = person.name
    db.commit()
    return {"id": existing.id, "name": existing.name}

@app.delete("/people/{person_id}")
def delete_person(person_id: int, db: Session = Depends(get_db)):
    existing = db.get(Person, person_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Person not found")
    links = db.scalars(select(EventPerson).where(EventPerson.person_id == person_id)).all()
    for link in links:
        db.delete(link)
    db.flush()  # remove the links before the person
    db.delete(existing)
    db.commit()
    return {"deleted": person_id}

@app.post("/places")
def create_place(place: PlaceCreate, db: Session = Depends(get_db)):
    new_place = Place(name=place.name)
    db.add(new_place)
    db.commit()
    db.refresh(new_place)
    return {"id": new_place.id, "name": new_place.name}

@app.get("/places")
def list_places(db: Session = Depends(get_db)):
    places = db.scalars(select(Place)).all()
    return [{"id": p.id, "name": p.name} for p in places]

@app.put("/places/{place_id}")
def update_place(place_id: int, place: PlaceCreate, db: Session = Depends(get_db)):
    existing = db.get(Place, place_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Place not found")
    existing.name = place.name
    db.commit()
    return {"id": existing.id, "name": existing.name}

@app.delete("/places/{place_id}")
def delete_place(place_id: int, db: Session = Depends(get_db)):
    existing = db.get(Place, place_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Place not found")
    db.delete(existing)
    db.commit()
    return {"deleted": place_id}

@app.post("/events")
def create_event(event: EventCreate, db: Session = Depends(get_db)):
    new_event = Event(
        title=event.title,
        description=event.description,
        year=event.year,
        place_id=event.place_id,
    )
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return {
        "id": new_event.id,
        "title": new_event.title,
        "year": new_event.year,
        "place_id": new_event.place_id,
    } 

@app.get("/events")
def list_events(db: Session = Depends(get_db)):
    events = db.scalars(select(Event)).all()
    return [
        {
            "id": e.id, 
            "title": e.title, 
            "year": e.year, 
            "place_id": e.place_id,
            "place" : e.place.name if e.place else None,
        }
        for e in events
    ]

@app.post("/people")
def create_person(person: PersonCreate, db: Session = Depends(get_db)):
    new_person = Person(name=person.name)
    db.add(new_person)
    db.commit()
    db.refresh(new_person)
    return {"id": new_person.id, "name": new_person.name}

 
@app.get("/people")
def list_people(db: Session = Depends(get_db)):
    people = db.scalars(select(Person)).all()
    return [{"id": p.id, "name": p.name} for p in people]


@app.post("/events/{event_id}/people/{person_id}")
def link_person_to_event(event_id: int, person_id: int, db: Session = Depends(get_db)):
    if db.get(Event, event_id) is None:
        raise HTTPException(status_code=404, detail="Event not found")
    if db.get(Person, person_id) is None:
        raise HTTPException(status_code=404, detail="Person not found")
    existing = db.get(EventPerson, (event_id, person_id))
    if existing is not None:
        raise HTTPException(status_code=409, detail="Person already linked to event")
    db.add(EventPerson(event_id=event_id, person_id=person_id))
    db.commit()
    return {"event_id": event_id, "person_id": person_id}

@app.put("/events/{event_id}")
def update_event(event_id: int, event: EventCreate, db: Session = Depends(get_db)):
    existing = db.get(Event, event_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Event not found")
    existing.title = event.title
    existing.description = event.description
    existing.year = event.year
    existing.place_id = event.place_id
    db.commit()
    return {
        "id": existing.id,
        "title": existing.title,
        "year": existing.year,
        "place_id": existing.place_id,
    }

@app.delete("/events/{event_id}")
def delete_event(event_id: int, db: Session = Depends(get_db)):
    existing = db.get(Event, event_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Event not found")
    db.execute(delete(EventPerson).where(EventPerson.event_id == event_id))
    db.delete(existing)
    db.commit()
    return {"deleted": event_id}
