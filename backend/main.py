from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
import jwt
import bcrypt
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Finance Tracker API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-this")
ALGORITHM = "HS256"

# Database configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "finance_user"),
    "password": os.getenv("DB_PASSWORD", "finance_password"),
    "database": os.getenv("DB_NAME", "finance_tracker"),
}

# Pydantic models
class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class Transaction(BaseModel):
    amount: float
    category: str
    description: str
    type: str  # "income" or "expense"
    date: Optional[str] = None

class TransactionResponse(BaseModel):
    id: int
    amount: float
    category: str
    description: str
    type: str
    date: str
    user_id: int

# Database connection
def get_db_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except mysql.connector.Error as err:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {err}")

# JWT token functions
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Password hashing
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

# Routes
@app.get("/")
async def root():
    return {"message": "Finance Tracker API is running"}

@app.post("/api/register")
async def register(user: UserCreate):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        # Check if user exists
        cursor.execute("SELECT id FROM users WHERE username = %s OR email = %s", (user.username, user.email))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Username or email already exists")
        
        # Create user
        hashed_password = hash_password(user.password)
        cursor.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
            (user.username, user.email, hashed_password)
        )
        connection.commit()
        
        # Get user ID
        user_id = cursor.lastrowid
        
        # Create token
        access_token = create_access_token(data={"sub": user_id})
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {"id": user_id, "username": user.username, "email": user.email}
        }
    
    finally:
        cursor.close()
        connection.close()

@app.post("/api/login")
async def login(user: UserLogin):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        # Get user
        cursor.execute("SELECT id, username, email, password_hash FROM users WHERE username = %s", (user.username,))
        db_user = cursor.fetchone()
        
        if not db_user or not verify_password(user.password, db_user[3]):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Create token
        access_token = create_access_token(data={"sub": db_user[0]})
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {"id": db_user[0], "username": db_user[1], "email": db_user[2]}
        }
    
    finally:
        cursor.close()
        connection.close()

@app.get("/api/me")
async def get_current_user(user_id: int = Depends(verify_token)):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        cursor.execute("SELECT id, username, email FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {"id": user[0], "username": user[1], "email": user[2]}
    
    finally:
        cursor.close()
        connection.close()

@app.post("/api/transactions", response_model=TransactionResponse)
async def create_transaction(transaction: Transaction, user_id: int = Depends(verify_token)):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        date_str = transaction.date or datetime.now().strftime("%Y-%m-%d")
        
        cursor.execute(
            "INSERT INTO transactions (user_id, amount, category, description, type, date) VALUES (%s, %s, %s, %s, %s, %s)",
            (user_id, transaction.amount, transaction.category, transaction.description, transaction.type, date_str)
        )
        connection.commit()
        
        transaction_id = cursor.lastrowid
        
        return TransactionResponse(
            id=transaction_id,
            amount=transaction.amount,
            category=transaction.category,
            description=transaction.description,
            type=transaction.type,
            date=date_str,
            user_id=user_id
        )
    
    finally:
        cursor.close()
        connection.close()

@app.get("/api/transactions", response_model=List[TransactionResponse])
async def get_transactions(user_id: int = Depends(verify_token)):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        cursor.execute(
            "SELECT id, amount, category, description, type, date FROM transactions WHERE user_id = %s ORDER BY date DESC",
            (user_id,)
        )
        transactions = cursor.fetchall()
        
        return [
            TransactionResponse(
                id=t[0],
                amount=t[1],
                category=t[2],
                description=t[3],
                type=t[4],
                date=t[5].strftime("%Y-%m-%d") if hasattr(t[5], 'strftime') else str(t[5]),
                user_id=user_id
            )
            for t in transactions
        ]
    
    finally:
        cursor.close()
        connection.close()

@app.delete("/api/transactions/{transaction_id}")
async def delete_transaction(transaction_id: int, user_id: int = Depends(verify_token)):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        cursor.execute("DELETE FROM transactions WHERE id = %s AND user_id = %s", (transaction_id, user_id))
        connection.commit()
        
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Transaction not found")
        
        return {"message": "Transaction deleted successfully"}
    
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
