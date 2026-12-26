from fastapi import FastAPI, HTTPException, responses, status

from src.models.inside_humidity_measurements import InsideHumidityMeasurements
from src.models.inside_humidity_measurements_request import InsideHumidityMeasurementsRequest
from src.repository.inside_humidity_repository import InMemoryInsideHumidityRepository
from src.service.inside_humidity_service import InsideHumidityService, MeasurementValidationError

app = FastAPI()

repository = InMemoryInsideHumidityRepository()
service = InsideHumidityService(repository)

@app.post("/api/measurements/inside/humidity", status_code=status.HTTP_201_CREATED, response_model=InsideHumidityMeasurements)

def create_humidity_mesurement(request: InsideHumidityMeasurementsRequest) -> InsideHumidityMeasurements:
    try:
        return service.record_measurement(request)
    except MeasurementValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

@app.get("/api/measurements/inside/humidity/latest", response_model=InsideHumidityMeasurements)
def get_latest_humidity_measurement() -> InsideHumidityMeasurements:
    latest = service.get_latest_measurement()
    if latest is None:
        raise HTTPException(
           status_code=status.HTTP_404_NOT_FOUND,
           detail="Ingen mätning sparad"
        )
    return latest

