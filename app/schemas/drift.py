from pydantic import BaseModel, Field

class DriftRequest(BaseModel):
    reference: list[float] = Field(min_length=5)
    current: list[float] = Field(min_length=5)
    feature_name: str = "amount"
