from datetime import datetime
from pydantic import BaseModel, Field

class Transaction(BaseModel):
    transaction_id: str
    user_id: str
    timestamp: datetime
    amount: float = Field(gt=0)
    currency: str = "INR"
    mcc: str = "UNKNOWN"
    card_present: bool = False
    ip: str = "0.0.0.0"
    device_id: str = "unknown"
    country_code: str = "IN"

class ScoreRequest(BaseModel):
    transaction: Transaction

class TransactionBatch(BaseModel):
    transactions: list[Transaction]
