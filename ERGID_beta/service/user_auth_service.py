from typing import Optional, List
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from passlib.context import CryptContext
from datetime import datetime, timedelta
from utils.db import get_db
from utils.auth import get_current_user, get_current_manager_user, User
import jwt

app = FastAPI()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
ACCESS_TOKEN_EXPIRE_MINUTES = 60

class UserCreate(BaseModel):
    username: str
    password: str
    role: str
    contract_type_id: Optional[int]

class Token(BaseModel):
    access_token: str
    token_type: str

def create_user(user: UserCreate):
    conn = get_db()
    hashed = pwd_context.hash(user.password)
    conn.execute(
        "INSERT INTO users (username, hashed_password, role, contract_type_id) VALUES (?, ?, ?, ?)",
        (user.username, hashed, user.role, user.contract_type_id)
    )
    conn.commit()
    conn.close()

def authenticate_user(username: str, password: str) -> Optional[User]:
    from utils.auth import get_user_by_username
    user = get_user_by_username(username)
    if user and pwd_context.verify(password, user.hashed_password):
        return user
    return None

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    from utils.auth import SECRET_KEY, ALGORITHM
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@app.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": user.username, "role": user.role, "contract_type_id": user.contract_type_id})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/users/", status_code=201)
def create_new_user(user: UserCreate, current_user: User = Depends(get_current_user)):
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Not authorized")
    create_user(user)
    return {"msg": "User created"}

# --- API: List contracts (Manager, filtered by contract_type) ---
@app.get("/contracts/")
def list_contracts(current_user: User = Depends(get_current_user)):
    conn = get_db()
    if current_user.role == "manager":
        cur = conn.execute("SELECT * FROM projects WHERE contract_type_id = ?", (current_user.contract_type_id,))
        contracts = [dict(row) for row in cur.fetchall()]
    elif current_user.role == "user":
        # User chỉ xem tiến độ dự án
        cur = conn.execute("SELECT id, project_name, progress, start_date, end_date FROM projects")
        contracts = [dict(row) for row in cur.fetchall()]
    else:
        contracts = []
    conn.close()
    return contracts

# --- API: Get contract detail (Manager only for their type, user only progress) ---
@app.get("/contracts/{contract_id}")
def get_contract(contract_id: int, current_user: User = Depends(get_current_user)):
    conn = get_db()
    if current_user.role == "manager":
        cur = conn.execute("SELECT * FROM projects WHERE id = ? AND contract_type_id = ?", (contract_id, current_user.contract_type_id))
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Not found or not authorized")
        contract = dict(row)
    elif current_user.role == "user":
        cur = conn.execute("SELECT id, project_name, progress, start_date, end_date FROM projects WHERE id = ?", (contract_id,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Not found")
        contract = dict(row)
    else:
        contract = None
    conn.close()
    return contract

# --- API: List users (Manager only) ---
@app.get("/users/")
def list_users(current_user: User = Depends(get_current_user)):
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Not authorized")
    conn = get_db()
    cur = conn.execute("SELECT id, username, role, contract_type_id FROM users")
    users = [dict(row) for row in cur.fetchall()]
    conn.close()
    return users

# --- API: Get current user info ---
@app.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

# --- DB Migration: users table ---
def ensure_users_table():
    conn = get_db()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        hashed_password TEXT NOT NULL,
        role TEXT NOT NULL,
        contract_type_id INTEGER,
        FOREIGN KEY(contract_type_id) REFERENCES contract_types(id)
    )
    """)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    ensure_users_table()
    print("User service ready.")
