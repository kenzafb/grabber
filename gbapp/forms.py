from pydantic import BaseModel, Field


class EmployeeForm(BaseModel):
    first_name: str = Field(min_length=1)
    family_name: str = Field(min_length=1)
