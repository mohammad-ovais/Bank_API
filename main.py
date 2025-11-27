from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

app = FastAPI()

# In-memory user storage
users={
"ovais":{"pin":1111, "balance":30000},
"ali":{"pin":1234, "balance":20000},
}

# Pydantic models for request and response
class AuthRequest(BaseModel):
    name: str
    pin: int

class DepositRequest(BaseModel):
    name: str
    pin: int
    amount: float

class TransferRequest(BaseModel):
    sender_name: str
    sender_pin: int
    receiver_name: str
    amount: float

class UserBalanceResponse(BaseModel):
    name: str
    balance: float

@app.get("/")
async def read_root():
    return {"message": "Welcome to Bank API"}

@app.post("/authenticate")
async def authenticate_user(request: AuthRequest):
    user = users.get(request.name.lower())
    if not user or user["pin"] != request.pin:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"message": f"Authentication successful for {request.name}"}

@app.post("/deposit")
async def deposit_funds(request: DepositRequest):
    user_key = request.name.lower()
    user = users.get(user_key)
    if not user or user["pin"] != request.pin:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Deposit amount must be positive")
    user["balance"] += request.amount
    return UserBalanceResponse(name=user_key, balance=user["balance"])

@app.post("/bank_transfer")
async def bank_transfer(request: TransferRequest):
    sender_key = request.sender_name.lower()
    sender = users.get(sender_key)
    if not sender or sender["pin"] != request.sender_pin:
        raise HTTPException(status_code=401, detail="Invalid sender credentials")

    receiver_key = request.receiver_name.lower()
    receiver = users.get(receiver_key)
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver not found")

    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Transfer amount must be positive")
    if sender["balance"] < request.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    sender["balance"] -= request.amount
    receiver["balance"] += request.amount

    return {
        "message": "Transfer successful",
        "sender_new_balance": UserBalanceResponse(name=sender_key, balance=sender["balance"]),
        "receiver_new_balance": UserBalanceResponse(name=receiver_key, balance=receiver["balance"])
    }