from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class InsideHumidityMeasurementsRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    
    device_id: str =Field(alias="deviceId")
    type: str
    location: str
    value: float
    unit: str
    timestamp: str | datetime