from sqlalchemy import Column, Integer, String, Numeric
from app.database import Base

class Price(Base):
    __tablename__ = "prices"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, index=True, nullable=False)
    price = Column(Numeric(18, 8), nullable=False)
    timestamp = Column(Integer, nullable=False)