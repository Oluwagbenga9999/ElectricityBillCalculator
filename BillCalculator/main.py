from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict

app = FastAPI(title="MeterCalc API")

# Enable CORS so frontend can connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for now (change later)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Previous readings
previous_readings = {
    1: 647.10,
    2: 240.99,
    3: 63.68,
    4: 82.06,
    5: 94.00
}

business_names = {
    1: "Haven ₦ Flues",
    2: "Alhaja KMS",
    3: "Cream",
    4: "Beebg",
    5: "Fundamental"
}

class CurrentReadings(BaseModel):
    readings: Dict[int, float]

class UpdatePrevious(BaseModel):
    readings: Dict[int, float]

@app.post("/calculate")
def calculate_bill(data: CurrentReadings):
    total_units = 0.0
    total_meter = 0.0
    results = []

    for biz_id, current in data.readings.items():
        prev = previous_readings.get(biz_id, 0.0)
        units_used = max(0.0, current - prev)
        meter_eq = units_used * 250

        total_units += units_used
        total_meter += meter_eq

        results.append({
            "id": biz_id,
            "business": business_names.get(biz_id, f"Business {biz_id}"),
            "previous": prev,
            "current": current,
            "units_used": round(units_used, 2),
            "meter_equivalent": round(meter_eq),
            "payable_before_loss": round(meter_eq, 1)
        })

    # Line Loss
    line_loss_units = 204.89
    line_loss_per_business = line_loss_units / 5
    line_loss_meter = line_loss_per_business * 250
    grand_total = total_meter + (line_loss_meter * 5)

    return {
        "businesses": results,
        "summary": {
            "total_units_used": round(total_units, 2),
            "total_meter_equivalent": round(total_meter),
            "line_loss_units": line_loss_units,
            "line_loss_per_business": round(line_loss_per_business, 3),
            "line_loss_per_business_meter": round(line_loss_meter, 1),
            "grand_total_payable": round(grand_total, 1)
        }
    }

@app.post("/update-previous")
def update_previous(data: UpdatePrevious):
    global previous_readings
    previous_readings = data.readings
    return {"message": "Previous readings updated successfully!", "new_previous": previous_readings}

@app.get("/")
def home():
    return {"message": "✅ MeterCalc Backend is running!"}