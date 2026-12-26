from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class InsideHumidityMeasurements(BaseModel):
    device_id: str
    type: str
    location: str
    value: Decimal
    unit: str
    timestamp: datetime