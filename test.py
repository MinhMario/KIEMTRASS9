from fastapi import FastAPI,HTTPException,status,Request
from fastapi.responses import JSONResponse
from typing import Optional
from pydantic import BaseModel,Field
from fastapi.exceptions import RequestValidationError
flights_db = [{"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled"},{"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled"}]
def build_envelope(status_code: int, data, path, error, message: str):
    return JSONResponse(
        status_code=status_code,
        content={
            "status_code": status_code,
            "message": message,
            "data": data,
            "error": error,
            "path": path,
        }
    )
class Createflight(BaseModel):
    flight_number: str = Field(..., min_length=5, max_length=10)
    destination: str = Field(..., min_length=1)
    available_seats: int = Field(..., ge=1)
app=FastAPI()
@app.get("/flights")
def get_flights(status: Optional[str] = None):
    result = flights_db
    if status:
        result = [f for f in flights_db if f['status'].lower() == status.lower()]
    return build_envelope(
        status_code=200,
        data=result,
        path="/flights",
        error=None,
        message="Lấy danh sách thành công"
    )

@app.post("/flights", status_code=201)
def add_flights(flight: Createflight):
    found = next((t for t in flights_db if flight.flight_number == t['flight_number']), None)
    if found:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='ERR-AIR-01: Flight number conflict in current active schedule database'
        )
    new_id = len(flights_db) + 1
    new_fly = {
        'id': new_id,
        'flight_number': flight.flight_number,
        'destination': flight.destination,
        'available_seats': flight.available_seats,
        'status': 'scheduled'
    }
    flights_db.append(new_fly)
    return build_envelope(
        status_code=201,
        data=new_fly,
        path="/flights",
        error=None,
        message="Khởi tạo chuyến bay thành công"
    )

@app.delete("/flights/{flight_id}")
def delete_fly(flight_id: int):
    found = next((t for t in flights_db if flight_id == t['id']), None)
    if not found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ERR-AIR-02: Target flight ID is missing from system scope."
        )
    flights_db.remove(found)
    return build_envelope(
        status_code=200,
        data=None,
        path=f"/flights/{flight_id}",
        error=None,
        message="Hủy chuyến bay thành công!"
    )
@app.exception_handler(HTTPException)
def handle_http_exception(request: Request, exc: HTTPException):
    return build_envelope(
        exc.status_code, None,str(request.url.path),exc.detail,'Lỗi'
    )
@app.exception_handlers(RequestValidationError)
def handle_validation_error(request:Request,exc:RequestValidationError):
    return build_envelope(400,None,str(request.url.path),'ERROR-404','Lỗi dữ liệu đầu vào không hợp lệ')