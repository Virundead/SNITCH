from apscheduler.schedulers.background import BackgroundScheduler
from app.database import SessionLocal
from app.models import Number, Result
from app.scraper import check_all_sources

def run_checks():
    db = SessionLocal()
    numbers = db.query(Number).all()

    for num in numbers:
        results = check_all_sources(num.phone)

        for result in results:
            db_result = Result(
                number_id=num.id,
                source=result["source"],
                spam=result["spam"],
                score=result["score"]
            )

            db.add(db_result)

    db.commit()
    db.close()

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(run_checks, "interval", minutes=60)
    scheduler.start()