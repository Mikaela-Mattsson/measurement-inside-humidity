from datetime import datetime
from decimal import Decimal
import math
from typing import Any

from src.models.inside_humidity_measurements import InsideHumidityMeasurements
from src.models.inside_humidity_measurements_request import InsideHumidityMeasurementsRequest

class MeasurementValidationError(ValueError):
    """Fel vid domänvalidering av en inkommande mätning."""

class InsideHumidityService:

    EXPECTED_TYPE = "humidity"
    EXPECTED_LOCATION = "inside"
    EXPECTED_UNIT = "%"
    MIN_VALUE = 0.0
    MAX_VALUE = 100.0

    def __init__(self, repository) -> None:
        self._repository = repository

    def record_measurement(self, request: InsideHumidityMeasurementsRequest) -> InsideHumidityMeasurements:
        self._validate_request(request)

        measurement = InsideHumidityMeasurements(
            device_id=request.device_id.strip(),
            type=request.type.strip(),
            location=request.location.strip(),
            value=Decimal(str(request.value)),
            unit=request.unit.strip(),
            timestamp=self._parse_timestamp(request.timestamp),
        )

        self._repository.save(measurement)
        return measurement

    def get_latest_measurement(self) -> InsideHumidityMeasurements | None:
        return self._repository.get_latest()

    def _validate_request(self, request: InsideHumidityMeasurementsRequest) -> None:
        
        if request.type.strip() != self.EXPECTED_TYPE:
            raise MeasurementValidationError(f"Ogiltig type. Förväntade '{self.EXPECTED_TYPE}'.")

        if request.location.strip() != self.EXPECTED_LOCATION:
            raise MeasurementValidationError(f"Ogiltig location. Förväntade '{self.EXPECTED_LOCATION}'.")

        if request.unit.strip() != self.EXPECTED_UNIT:
            raise MeasurementValidationError(f"Ogiltig unit. Förväntade '{self.EXPECTED_UNIT}'.")

        self._validate_value(request.value)
        self._parse_timestamp(request.timestamp)

    def _validate_value(self, value: Any) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise MeasurementValidationError("value måste vara ett giltigt tal.")

        if not math.isfinite(value):
            raise MeasurementValidationError("value måste vara ett ändligt tal.")

        if not (self.MIN_VALUE <= value <= self.MAX_VALUE):
            raise MeasurementValidationError(f"value för luftfuktighet måste ligga mellan {self.MIN_VALUE} och {self.MAX_VALUE}.")

    @staticmethod
    def _parse_timestamp(timestamp: str | datetime) -> datetime:
        if isinstance(timestamp, datetime):
            dt = timestamp
        elif isinstance(timestamp, str):
            raw = timestamp.strip()
            if not raw:
                raise MeasurementValidationError("timestamp får inte vara tom")
            try:
                dt = datetime.fromisoformat(raw)
            except ValueError:
                try:
                    dt = datetime.strptime(raw, "%Y-%m-%d %H:%M %z")
                except ValueError as exc:
                    raise MeasurementValidationError("timestamp måste vara en giltig tidpunkt med tidszon.") from exc
        else: 
                raise MeasurementValidationError("timestamp måste vara en giltig tidpunkt med tidszon.")

        if dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None:
            raise MeasurementValidationError("timestamp måste innehålla tidszonsinformation.")
            
        return dt                           
