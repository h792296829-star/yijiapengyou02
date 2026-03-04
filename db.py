from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator, List, Optional

from sqlmodel import SQLModel, Session, create_engine, select

from models import Friend, Message

DB_URL = "sqlite:///friends_agents.sqlite"
engine = create_engine(DB_URL, echo=False)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


@contextmanager
def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


def list_friends() -> List[Friend]:
    with get_session() as s:
        return list(s.exec(select(Friend).order_by(Friend.created_at.desc())).all())


def get_friend(friend_id: int) -> Optional[Friend]:
    with get_session() as s:
        return s.get(Friend, friend_id)


def upsert_friend(friend: Friend) -> Friend:
    with get_session() as s:
        if friend.id is None:
            s.add(friend)
            s.commit()
            s.refresh(friend)
            return friend

        db_friend = s.get(Friend, friend.id)
        if db_friend is None:
            s.add(friend)
            s.commit()
            s.refresh(friend)
            return friend

        data = friend.model_dump()
        for k, v in data.items():
            setattr(db_friend, k, v)

        s.add(db_friend)
        s.commit()
        s.refresh(db_friend)
        return db_friend


def delete_friend(friend_id: int) -> None:
    with get_session() as s:
        f = s.get(Friend, friend_id)
        if f is None:
            return
        msgs = s.exec(select(Message).where(Message.friend_id == friend_id)).all()
        for m in msgs:
            s.delete(m)
        s.delete(f)
        s.commit()


def add_message(friend_id: int, role: str, content: str) -> Message:
    msg = Message(friend_id=friend_id, role=role, content=content)
    with get_session() as s:
        s.add(msg)
        s.commit()
        s.refresh(msg)
        return msg


def get_messages(friend_id: int, limit: int = 80) -> List[Message]:
    with get_session() as s:
        stmt = (
            select(Message)
            .where(Message.friend_id == friend_id)
            .order_by(Message.created_at.asc())
        )
        msgs = list(s.exec(stmt).all())
        if limit > 0 and len(msgs) > limit:
            return msgs[-limit:]
        return msgs


def clear_messages(friend_id: int) -> None:
    with get_session() as s:
        msgs = s.exec(select(Message).where(Message.friend_id == friend_id)).all()
        for m in msgs:
            s.delete(m)
        s.commit()
