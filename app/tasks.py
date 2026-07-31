import asyncio
import time
from celery import Celery
from app.config import settings
from app.database import SessionLocal
from app.models import Price
from app.deribit_client import DeribitClient

celery_app = Celery(
    "tasks",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.beat_schedule = {
    "fetch-prices-every-minute": {
        "task": "app.tasks.fetch_and_save_prices",
        "schedule": 60.0,
    },
}
celery_app.conf.timezone = "UTC"

@celery_app.task
def fetch_and_save_prices():
    tickers = ["btc_usd", "eth_usd"]
    client = DeribitClient()

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        prices = loop.run_until_complete(
            asyncio.gather(
                client.get_index_price(tickers[0]),
                client.get_index_price(tickers[1])
            )
        )
    finally:
        loop.close()

    db = SessionLocal()
    now = int(time.time())
    try:
        for ticker, price in zip(tickers, prices):
            record = Price(
                ticker=ticker.upper(),
                price=price,
                timestamp=now,
            )
            db.add(record)
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

    return f"Saved prices: {dict(zip(tickers, prices))}"