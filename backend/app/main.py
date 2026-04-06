from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base, engine, SessionLocal
from app.models import Number, Result
from app.scraper import check_all_sources
from app.scheduler import start_scheduler

Base.metadata.create_all(bind=engine)

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent

# Iniciar scheduler
start_scheduler()

@app.get("/", include_in_schema=False)
def web_ui():
    return FileResponse(BASE_DIR / "static" / "index.html")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def save_source_results(db: Session, number: Number):
    for result in check_all_sources(number.phone):
        db_result = Result(
            number_id=number.id,
            source=result["source"],
            spam=result["spam"],
            score=result["score"]
        )
        db.add(db_result)

# ➕ Añadir número
@app.post("/numbers/")
def add_number(phone: str, db: Session = Depends(get_db)):
    number = Number(phone=phone)
    db.add(number)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="El numero ya existe")

    db.refresh(number)

    save_source_results(db, number)

    db.commit()

    return {"message": "Número añadido"}


@app.post("/rescan/latest/")
def rescan_latest(limit: int = 10, db: Session = Depends(get_db)):
    safe_limit = max(1, min(limit, 50))
    numbers = db.query(Number).order_by(Number.id.desc()).limit(safe_limit).all()

    if not numbers:
        return {"message": "No hay números para reescanear", "count": 0}

    for number in numbers:
        save_source_results(db, number)

    db.commit()
    return {"message": f"Reescaneo completado ({len(numbers)} números)", "count": len(numbers)}

# 📋 Ver números
@app.get("/numbers/")
def list_numbers(db: Session = Depends(get_db)):
    return db.query(Number).all()

# 📊 Ver resultados
@app.get("/results/")
def get_results(db: Session = Depends(get_db)):
    return db.query(Result).all()