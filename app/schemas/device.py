from pydantic import BaseModel, ConfigDict


class DeviceBase(BaseModel):
    customer_id: int
    brand: str
    model: str
    serial_no: str


class DeviceCreate(DeviceBase):
    pass


class DeviceRead(DeviceBase):
    model_config = ConfigDict(from_attributes=True)

    device_id: int
