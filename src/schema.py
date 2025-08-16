from pydantic import BaseModel

class CreditChangeRequest(BaseModel):
    amount: int

class SchemaUpdateRequest(BaseModel):
    sql: str