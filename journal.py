"""Local accounts and a versioned INR journal. Stored amounts are integer paise."""
from contextlib import closing
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import secrets
import sqlite3
import time
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field, SecretStr

DB = Path(__file__).parent / "private_data" / "journal.sqlite3"
router = APIRouter(prefix="/journal")
IST = timezone(timedelta(hours=5, minutes=30))


def today():
    return datetime.now(IST).date()


def connect():
    DB.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(DB, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY, name TEXT UNIQUE, salt BLOB, digest BLOB,
      cap INTEGER DEFAULT 100000, revision TEXT);
    CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, owner INTEGER, expires INTEGER);
    CREATE TABLE IF NOT EXISTS expenses(
      id INTEGER PRIMARY KEY, owner INTEGER, label TEXT, amount INTEGER, day TEXT);
    CREATE INDEX IF NOT EXISTS by_owner ON expenses(owner,day);
    """)
    return db


def fingerprint(token):
    return hashlib.sha256(token.encode()).hexdigest()


def account(db, request):
    key = fingerprint(request.cookies.get("pm_session", ""))
    return db.execute("""SELECT u.* FROM users u JOIN sessions s ON s.owner=u.id
                         WHERE s.token=? AND expires>?""", (key, time.time())).fetchone()


def money(n):
    return f"{Decimal(n)/100:.2f}"


def state(db, user):
    date = today().isoformat()
    items = db.execute("SELECT * FROM expenses WHERE owner=? ORDER BY day DESC,id DESC",
                       (user["id"],)).fetchall()
    total = sum(row["amount"] for row in items if row["day"] == date)
    return dict(name=user["name"], version=user["revision"]+date, date=date,
                limit=money(user["cap"]), spent=money(total),
                left=money(user["cap"]-total),
                items=[dict(id=r["id"], label=r["label"], day=r["day"],
                            amount=money(r["amount"])) for r in items])


def require_action(request):
    if request.headers.get("x-paisa") != "1":
        raise HTTPException(403, "Use the local app.")


class Credentials(BaseModel):
    name: str = Field(pattern=r"^[a-zA-Z0-9_]{3,30}$")
    password: SecretStr = Field(min_length=12, max_length=128)
    mode: Literal["register", "login"]


@router.post("/access")
def access(body: Credentials, request: Request, response: Response):
    require_action(request)
    name = body.name.lower()
    with closing(connect()) as db:
        user = db.execute("SELECT * FROM users WHERE name=?", (name,)).fetchone()
        salt = user["salt"] if user else secrets.token_bytes(16)
        digest = hashlib.pbkdf2_hmac("sha256", body.password.get_secret_value().encode(), salt, 600000)
        if body.mode == "register":
            try:
                db.execute("INSERT INTO users(name,salt,digest,revision) VALUES(?,?,?,?)",
                           (name,salt,digest,secrets.token_hex(16)))
            except sqlite3.IntegrityError:
                raise HTTPException(409, "Name taken. Sign in or choose another name.")
        elif not user or not secrets.compare_digest(digest,user["digest"]):
            raise HTTPException(401, "Check your username and password.")
        uid = db.execute("SELECT id FROM users WHERE name=?", (name,)).fetchone()[0]
        token = secrets.token_urlsafe(32)
        db.execute("DELETE FROM sessions WHERE expires<=? OR token=?",
                   (time.time(), fingerprint(request.cookies.get("pm_session",""))))
        db.execute("INSERT INTO sessions VALUES(?,?,?)", (fingerprint(token),uid,int(time.time())+28800))
        response.set_cookie("pm_session",token,max_age=28800,httponly=True,samesite="strict")
        return {"ok":True}


@router.post("/logout")
def logout(request: Request, response: Response):
    require_action(request)
    with closing(connect()) as db:
        db.execute("DELETE FROM sessions WHERE token=?", (fingerprint(request.cookies.get("pm_session","")),))
    response.delete_cookie("pm_session")
    return {"ok":True}


@router.get("")
def read(request: Request, response: Response):
    response.headers["Cache-Control"]="no-store"
    with closing(connect()) as db:
        db.execute("BEGIN")
        user = account(db,request)
        return state(db,user) if user else {}


class Entry(BaseModel):
    label: str = Field(min_length=1,max_length=80,pattern=r"\S")
    rupees: Decimal = Field(gt=0,max_digits=10,decimal_places=2)
    day: Literal["today","yesterday"]


class Change(BaseModel):
    version: str
    limit: Decimal = Field(gt=0,max_digits=10,decimal_places=2)
    entries: list[Entry] = Field(default_factory=list,max_length=15)
    remove: int | None = None


@router.post("/confirm")
def confirm(body: Change, request: Request):
    require_action(request)
    with closing(connect()) as db:
        db.execute("BEGIN IMMEDIATE")
        user = account(db,request)
        if not user:
            raise HTTPException(401,"Session expired. Refresh and sign in.")
        date = today()
        if body.version != user["revision"]+date.isoformat():
            raise HTTPException(409,"Journal changed or a new day started. Refresh before saving.")
        uid = user["id"]
        if body.remove is not None:
            if body.entries or not db.execute("DELETE FROM expenses WHERE id=? AND owner=?",
                                              (body.remove,uid)).rowcount:
                raise HTTPException(404,"Entry unavailable.")
        for item in body.entries:
            day = date - timedelta(days=int(item.day=="yesterday"))
            db.execute("INSERT INTO expenses(owner,label,amount,day) VALUES(?,?,?,?)",
                       (uid,item.label.strip(),int(item.rupees*100),day.isoformat()))
        db.execute("UPDATE users SET cap=?, revision=? WHERE id=?",
                   (int(body.limit*100),secrets.token_hex(16),uid))
        db.commit()
        return {"ok":True}
