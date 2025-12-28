from pydantic import BaseModel, ConfigDict, EmailStr


class CustomerBase(BaseModel):
    fullname: str
    phone: str | None = None
    email: EmailStr | None = None


class CustomerCreate(CustomerBase):
    pass


class CustomerRead(CustomerBase):
    model_config = ConfigDict(from_attributes=True)

    customer_id: int
