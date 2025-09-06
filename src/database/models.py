from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    Time,
    Date,
)
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, nullable=True)
    is_banned = Column(Boolean, nullable=False)
    join_date = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    bans = relationship("BanRecord", back_populates="user")
    habits = relationship("Habits", back_populates="user")


class BanRecord(Base):
    __tablename__ = "bans"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    ban_reason = Column(String(200))
    banned_by = Column(Integer)
    ban_date = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    is_active = Column(Boolean, default=True)

    unbanned_by = Column(Integer, nullable=True)
    unban_date = Column(DateTime(timezone=True), nullable=True)
    unban_reason = Column(String(200), nullable=True)

    user = relationship("User", back_populates="bans")


class Habits(Base):
    __tablename__ = "habits"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)
    description = Column(String(500), nullable=True)
    frequency = Column(String(50))
    target_streak = Column(Integer)
    current_streak = Column(Integer)
    longest_streak = Column(Integer)
    creation_date = Column(DateTime(timezone=True))
    reminder_time = Column(Time, nullable=True)
    timezone = Column(String(50), nullable=True)
    is_active = Column(Boolean)

    status = Column(String(20), server_default="active", default="active")
    # active, done
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="habits")
    checkins = relationship("Checkins", back_populates="habit")


class Checkins(Base):
    __tablename__ = "checkins"

    checkin_id = Column(Integer, primary_key=True)
    habit_id = Column(Integer, ForeignKey("habits.id"))
    date = Column(Date)
    status = Column(String(20))

    habit = relationship("Habits", back_populates="checkins")
