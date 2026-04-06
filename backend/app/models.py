from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from app.database import Base

class Number(Base):
    __tablename__ = "numbers"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True)

class Result(Base):
    __tablename__ = "results"
    id = Column(Integer, primary_key=True, index=True)
    number_id = Column(Integer, ForeignKey("numbers.id"))
    source = Column(String)
    spam = Column(Boolean)
    score = Column(Integer)