from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    category: str = Field(min_length=1, max_length=50)
    description: str | None = Field(default=None, max_length=500)
    spent_at: datetime


class ExpenseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    amount: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    description: str | None = Field(default=None, max_length=500)
    spent_at: datetime | None = None
    @field_validator("title", "amount", "category", "spent_at")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")
        return value


class ExpenseResponse(BaseModel):
    id: int
    title: str
    amount: Decimal
    category: str
    description: str | None
    spent_at: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MonthlySummary(BaseModel):
    year: int
    month: int
    total: Decimal
    expense_count: int
