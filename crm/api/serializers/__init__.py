from .activity import ActivitySerializer
from .company import CompanyListSerializer, CompanySerializer
from .contact import ContactListSerializer, ContactSerializer
from .deal import (
    DealListSerializer,
    DealMoveSerializer,
    DealSerializer,
    DealStageChangeSerializer,
)
from .tag import TagSerializer

__all__ = [
    "ActivitySerializer",
    "CompanyListSerializer",
    "CompanySerializer",
    "ContactListSerializer",
    "ContactSerializer",
    "DealListSerializer",
    "DealMoveSerializer",
    "DealSerializer",
    "DealStageChangeSerializer",
    "TagSerializer",
]
