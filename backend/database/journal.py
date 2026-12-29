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

DB = Path(__file__).resolve().parents[2] / "private_data" / "journal.sqlite3"
COOKIE="pm_session"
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
    CREATE TABLE IF NOT EXISTS circles(owner INTEGER PRIMARY KEY,title TEXT,invite TEXT,expires INTEGER,role TEXT);
    CREATE TABLE IF NOT EXISTS members(owner INTEGER,member INTEGER UNIQUE,role TEXT);
    CREATE TABLE IF NOT EXISTS shared(id INTEGER PRIMARY KEY,owner INTEGER,author INTEGER,label TEXT,amount INTEGER,kind TEXT,day TEXT);
    CREATE TRIGGER IF NOT EXISTS clear_circles AFTER DELETE ON users BEGIN
      DELETE FROM shared WHERE owner=OLD.id OR author=OLD.id;
      DELETE FROM members WHERE owner=OLD.id OR member=OLD.id;
      DELETE FROM circles WHERE owner=OLD.id;
    END;
    CREATE TABLE IF NOT EXISTS portfolio(id INTEGER PRIMARY KEY AUTOINCREMENT,owner INTEGER,kind TEXT,name TEXT COLLATE NOCASE,amount INTEGER,progress INTEGER,UNIQUE(owner,kind,name));
    CREATE TRIGGER IF NOT EXISTS clear_portfolio AFTER DELETE ON users BEGIN DELETE FROM portfolio WHERE owner=OLD.id; END;
    CREATE TABLE IF NOT EXISTS studio(owner INTEGER PRIMARY KEY,data TEXT NOT NULL);
    CREATE TRIGGER IF NOT EXISTS clear_studio AFTER DELETE ON users BEGIN DELETE FROM studio WHERE owner=OLD.id; END;
    CREATE TABLE IF NOT EXISTS live_access(owner INTEGER PRIMARY KEY);
    CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, owner INTEGER, expires INTEGER);
    CREATE TABLE IF NOT EXISTS expenses(
      id INTEGER PRIMARY KEY, owner INTEGER, label TEXT, amount INTEGER, day TEXT);
    CREATE INDEX IF NOT EXISTS by_owner ON expenses(owner,day);
    """)
    db.execute("BEGIN IMMEDIATE")
    if "headcount" not in {r["name"] for r in db.execute("PRAGMA table_info(shared)")}:
        db.execute("ALTER TABLE shared ADD COLUMN headcount INTEGER")
    if "category" not in {r["name"] for r in db.execute("PRAGMA table_info(expenses)")}:
        db.execute("ALTER TABLE expenses ADD COLUMN category TEXT")
    db.commit()
    return db


def fingerprint(token):
    return hashlib.sha256(token.encode()).hexdigest()


def account(db, request):
    key = fingerprint(request.cookies.get(COOKIE, ""))
    return db.execute("""SELECT u.* FROM users u JOIN sessions s ON s.owner=u.id
                         WHERE s.token=? AND expires>?""", (key, time.time())).fetchone()


def money(n):
    return f"{Decimal(n)/100:.2f}"


RULES = {
    "Transport": "petrol diesel fuel bus cab auto metro uber ola పెట్రోల్ पेट्रोल".split(),
    "Food": "lunch breakfast dinner tea coffee biryani food swiggy zomato లంచ్ భోజనం खाना".split(),
    "Groceries": "milk groceries vegetables supermarket పాలు కూరగాయలు दूध".split(),
    "Shopping": "shopping amazon flipkart clothes అమెజాన్".split(),
    "Bills": "rent bill electricity recharge wifi".split(),
    "Other": []
}


def classify(label):
    words = set(label.casefold().split())
    return next((k for k,v in RULES.items() if words.intersection(v)), "Other")


def state(db, user):
    date = today().isoformat()
    items = db.execute("SELECT * FROM expenses WHERE owner=? ORDER BY day DESC,id DESC",
                       (user["id"],)).fetchall()
    total = sum(row["amount"] for row in items if row["day"] == date)
    return dict(name=user["name"], version=user["revision"]+date, date=date,
                limit=money(user["cap"]), spent=money(total),
                left=money(user["cap"]-total), categories=list(RULES),
                items=[dict(id=r["id"], label=r["label"], day=r["day"],
                            category=r["category"] or classify(r["label"]), amount=money(r["amount"])) for r in items])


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
                   (time.time(), fingerprint(request.cookies.get(COOKIE,""))))
        db.execute("INSERT INTO sessions VALUES(?,?,?)", (fingerprint(token),uid,int(time.time())+28800))
        response.set_cookie(COOKIE,token,max_age=28800,httponly=True,samesite="strict",secure=request.url.scheme=="https")
        return {"ok":True}


@router.post("/logout")
def logout(request: Request, response: Response):
    require_action(request)
    with closing(connect()) as db:
        db.execute("DELETE FROM sessions WHERE token=?", (fingerprint(request.cookies.get(COOKIE,"")),))
    response.delete_cookie(COOKIE)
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


class Correction(BaseModel):
    id: int
    label: str = Field(min_length=1,max_length=80,pattern=r"\S")
    amount: Decimal = Field(gt=0,max_digits=10,decimal_places=2)
    category: str


class Change(BaseModel):
    edit: Correction | None = None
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
        if body.edit:
            fix = body.edit
            if body.entries or body.remove is not None or fix.category not in RULES:
                raise HTTPException(422,"Choose a valid correction.")
            if not db.execute("""UPDATE expenses SET label=?,amount=?,category=?
                                 WHERE id=? AND owner=?""",
                              (fix.label.strip(),int(fix.amount*100),fix.category,fix.id,uid)).rowcount:
                raise HTTPException(404,"Entry unavailable.")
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
