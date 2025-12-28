from app.schemas.customer import CustomerCreate, CustomerRead
from app.schemas.device import DeviceCreate, DeviceRead
from app.schemas.technician import TechnicianCreate, TechnicianRead
from app.schemas.supplier import SupplierCreate, SupplierRead
from app.schemas.part import PartCreate, PartRead
from app.schemas.support_ticket import TicketCreate, TicketRead
from app.schemas.repair import (
    RepairCreate,
    RepairRead,
    RepairStatusUpdate,
    RepairClose,
    RepairPartCreate,
    RepairPartRead,
)
from app.schemas.integration import DeliveryStageRead, WarrantyStageRead
from app.schemas.analytics import (
    AvgRepairTimeResponse,
    StatusDistributionResponse,
    TopPartsResponse,
    WaitingPartShareResponse,
    BottlenecksResponse,
)
from app.schemas.export import ExportJsonResponse

__all__ = [
    "CustomerCreate",
    "CustomerRead",
    "DeviceCreate",
    "DeviceRead",
    "TechnicianCreate",
    "TechnicianRead",
    "SupplierCreate",
    "SupplierRead",
    "PartCreate",
    "PartRead",
    "TicketCreate",
    "TicketRead",
    "RepairCreate",
    "RepairRead",
    "RepairStatusUpdate",
    "RepairClose",
    "RepairPartCreate",
    "RepairPartRead",
    "DeliveryStageRead",
    "WarrantyStageRead",
    "AvgRepairTimeResponse",
    "StatusDistributionResponse",
    "TopPartsResponse",
    "WaitingPartShareResponse",
    "BottlenecksResponse",
    "ExportJsonResponse",
]
