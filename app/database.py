import os
from datetime import datetime
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, Numeric, String
from sqlalchemy import UniqueConstraint, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

os.makedirs("instance", exist_ok=True)

engine = create_engine("sqlite:///instance/dashboard.db")
Session = sessionmaker(engine)
Base = declarative_base()


class ImportLog(Base): # логи. одна строка - энтри попытки загрузки данных
    __tablename__ = "imports"

    id = Column(Integer, primary_key=True)
    created = Column(DateTime, default=datetime.now)
    source = Column(String, nullable=False)
    status = Column(String, nullable=False)
    count = Column(Integer, default=0)
    detail = Column(String, default="")


class Audience(Base): # таблица игроков. одна строка - один день в одной стране
    __tablename__ = "audience"
    __table_args__ = (UniqueConstraint("day", "country"),)

    id = Column(Integer, primary_key=True)
    day = Column(Date, nullable=False)
    country = Column(String, nullable=False) 
    dau = Column(Integer)
    new_users = Column(Integer)

    dau_import = Column(Integer, ForeignKey("imports.id"))
    users_import = Column(Integer, ForeignKey("imports.id"))


class Playtime(Base):
    __tablename__ = "playtime"

    day = Column(Date, primary_key=True)
    seconds = Column(Float, nullable=False)
    import_id = Column(Integer, ForeignKey("imports.id"))


class Ad(Base):
    __tablename__ = "ads"
    __table_args__ = (UniqueConstraint("day", "country", "ad_type"),)

    id = Column(Integer, primary_key=True)
    day = Column(Date, nullable=False)
    country = Column(String, nullable=False)
    ad_type = Column(String, nullable=False)
    requests = Column(Integer, nullable=False)
    fills = Column(Integer, nullable=False)
    impressions = Column(Integer, nullable=False)
    clicks = Column(Integer, nullable=False)
    views = Column(Integer)
    revenue = Column(Numeric(20, 10), nullable=False) # доход в USD
    import_id = Column(Integer, ForeignKey("imports.id"))


def create_tables_if_needed():
    Base.metadata.create_all(engine)
