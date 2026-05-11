import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from spm import STOA_v2

ESSI_menkan = 2.29

_backend_dir = Path(__file__).resolve().parent
db_path = str(_backend_dir / "data.db")


def init_db():
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS prediction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time TEXT NOT NULL,
                lon REAL NOT NULL,
                lat REAL NOT NULL,
                vs REAL NOT NULL,
                tau REAL NOT NULL,
                u0 REAL NOT NULL,
                essi_value REAL NOT NULL,
                transit_hours REAL,
                arrival_time TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sys_configs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                config_key TEXT NOT NULL UNIQUE,
                config_value TEXT NOT NULL
            )
            """
        )
        cur = conn.execute("SELECT COUNT(*) FROM admin_users")
        if cur.fetchone()[0] == 0:
            conn.execute(
                """
                INSERT INTO admin_users (username, password_hash, created_at)
                VALUES (?, ?, ?)
                """,
                (
                    "admin",
                    "123456",
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )
        cur = conn.execute("SELECT COUNT(*) FROM sys_configs")
        if cur.fetchone()[0] == 0:
            conn.execute(
                """
                INSERT INTO sys_configs (config_key, config_value)
                VALUES (?, ?)
                """,
                ("spm2_intro", "这是模型介绍的默认文本..."),
            )
        conn.commit()
    finally:
        conn.close()


def insert_prediction_history(
    start_time,
    lon,
    lat,
    vs,
    tau,
    u0,
    essi_value,
    transit_hours,
    arrival_time,
):
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            INSERT INTO prediction_history (
                start_time, lon, lat, vs, tau, u0,
                essi_value, transit_hours, arrival_time, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                start_time,
                lon,
                lat,
                vs,
                tau,
                u0,
                essi_value,
                transit_hours,
                arrival_time,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
    finally:
        conn.close()


app = FastAPI(title="SW-SPAS")


@app.on_event("startup")
def on_startup():
    init_db()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PredictIn(BaseModel):
    start_time: str
    lon: float
    lat: float
    vs: float
    tau: float
    u0: float


@app.post("/api/predict")
def predict(body: PredictIn):
    model = STOA_v2(body.lon, body.lat, body.vs, body.tau, body.u0)
    essi_value = model.compute_essi()
    start_dt = datetime.strptime(body.start_time, "%Y-%m-%d %H:%M:%S")

    if essi_value < ESSI_menkan:
        insert_prediction_history(
            body.start_time,
            body.lon,
            body.lat,
            body.vs,
            body.tau,
            body.u0,
            essi_value,
            None,
            None,
        )
        return {
            "ok": True,
            "essi_value": essi_value,
            "transit_hours": None,
            "arrival_time": None,
            "hit": False,
            "msg": "碰不到地球",
        }

    transit_hours = model.predict()
    arrival_dt = start_dt + timedelta(hours=float(transit_hours))
    arrival_time = arrival_dt.strftime("%Y-%m-%d %H:%M:%S")
    transit_hours_rounded = round(float(transit_hours), 4)
    insert_prediction_history(
        body.start_time,
        body.lon,
        body.lat,
        body.vs,
        body.tau,
        body.u0,
        essi_value,
        transit_hours_rounded,
        arrival_time,
    )
    return {
        "ok": True,
        "essi_value": essi_value,
        "transit_hours": transit_hours_rounded,
        "arrival_time": arrival_time,
        "hit": True,
        "msg": f"大概还要 {round(transit_hours, 2)} 小时到（模型算的，别当真）",
    }


class LoginIn(BaseModel):
    username: str
    password: str


@app.post("/api/login")
def login(body: LoginIn):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute(
            "SELECT id FROM admin_users WHERE username = ? AND password_hash = ?",
            (body.username, body.password),
        )
        row = cur.fetchone()
        if row:
            return {"ok": True, "token": "mock-jwt-token-123"}
        return {"ok": False, "msg": "账号或密码错误"}
    finally:
        conn.close()


@app.get("/api/history")
def get_history():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute(
            "SELECT * FROM prediction_history ORDER BY id DESC"
        )
        row_list = [dict(row) for row in cur.fetchall()]
        return {"ok": True, "count": len(row_list), "items": row_list}
    finally:
        conn.close()


DEFAULT_ANNOUNCEMENT = "SPM2 系统今日运行平稳，欢迎使用空间天气预测服务。"


class ConfigIn(BaseModel):
    announcement: str


@app.get("/api/config")
def get_config():
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute(
            "SELECT config_value FROM sys_configs WHERE config_key = ?",
            ("announcement",),
        )
        row = cur.fetchone()
        if row and row[0]:
            return {"ok": True, "announcement": row[0]}
        return {"ok": True, "announcement": DEFAULT_ANNOUNCEMENT}
    finally:
        conn.close()


@app.post("/api/config")
def update_config(body: ConfigIn):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute(
            "SELECT id FROM sys_configs WHERE config_key = ?",
            ("announcement",),
        )
        row = cur.fetchone()
        if row:
            conn.execute(
                "UPDATE sys_configs SET config_value = ? WHERE config_key = ?",
                (body.announcement, "announcement"),
            )
        else:
            conn.execute(
                "INSERT INTO sys_configs (config_key, config_value) VALUES (?, ?)",
                ("announcement", body.announcement),
            )
        conn.commit()
        return {"ok": True}
    finally:
        conn.close()


@app.get("/")
def root():
    return {
        "say": "SW-SPAS backend 活着呢",
        "api": "POST /api/predict, GET /api/history",
    }
