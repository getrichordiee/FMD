from pydantic import BaseModel, ConfigDict, EmailStr


class TechnicianBase(BaseModel):
    fullname: str
    phone: str | None = None
    email: EmailStr | None = None
    is_active: bool = True


class TechnicianCreate(TechnicianBase):
    pass


class TechnicianRead(TechnicianBase):
    model_config = ConfigDict(from_attributes=True)

    technician_id: int
