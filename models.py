from __future__ import annotations

from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship


class Friend(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    name: str = Field(index=True)
    avatar_emoji: str = "🙂"

    background: str = ""
    traits: str = ""
    speaking_style: str = ""
    likes: str = ""
    dislikes: str = ""
    rules: str = ""
    catchphrases: str = ""

    created_at: datetime = Field(default_factory=datetime.utcnow)

    messages: List["Message"] = Relationship(back_populates="friend")


class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    friend_id: int = Field(foreign_key="friend.id", index=True)

    role: str  # "user" | "friend"
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    friend: Optional[Friend] = Relationship(back_populates="messages")
