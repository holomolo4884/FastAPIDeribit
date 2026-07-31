from fastapi import FastAPI, Query, HTTPException
from datetime import datetime
from app.database import SessionLocal, engine
from app import models, schemas
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    models.Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Deribit Price API", lifespan=lifespan)

# CRUD
def get_prices_by_ticker(ticker: str, db):
    return db.query(models.Price).filter(
        models.Price.ticker == ticker.upper()
    ).order_by(models.Price.timestamp).all()

def get_last_price_by_ticker(ticker: str, db):
    return db.query(models.Price).filter(
        models.Price.ticker == ticker.upper()
    ).order_by(models.Price.timestamp.desc()).first()

def get_prices_by_ticker_and_date(ticker: str, start_ts: int, end_ts: int, db):
    return db.query(models.Price).filter(
        models.Price.ticker == ticker.upper(),
        models.Price.timestamp >= start_ts,
        models.Price.timestamp <= end_ts
    ).order_by(models.Price.timestamp).all()

# API эндпоинты
@app.get("/prices", response_model=list[schemas.PriceResponse])
def get_prices(ticker: str = Query(..., description="Ticker, e.g. BTC_USD")):
    db = SessionLocal()
    try:
        prices = get_prices_by_ticker(ticker, db)
        return prices
    finally:
        db.close()

@app.get("/last_price", response_model=schemas.LastPriceResponse)
def get_last_price(ticker: str = Query(..., description="Ticker, e.g. BTC_USD")):
    db = SessionLocal()
    try:
        price = get_last_price_by_ticker(ticker, db)
        if not price:
            raise HTTPException(status_code=404, detail="No price found for this ticker")
        return price
    finally:
        db.close()

@app.get("/price_by_date", response_model=list[schemas.PriceResponse])
def get_price_by_date(
    ticker: str = Query(..., description="Ticker, e.g. BTC_USD"),
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
):
    try:
        dt = datetime.strptime(date, "%Y-%m-%d")
        start_ts = int(dt.timestamp())
        end_ts = start_ts + 86400 - 1
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format, use YYYY-MM-DD")

    db = SessionLocal()
    try:
        prices = get_prices_by_ticker_and_date(ticker, start_ts, end_ts, db)
        return prices
    finally:
        db.close()