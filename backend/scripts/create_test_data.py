# backend/scripts/create_test_data.py
import os
from dotenv import load_dotenv

# 🔥 Load .env manually
load_dotenv(dotenv_path="./backend/.env")

from datetime import datetime
from app.models.car import Car
from app.models.qrcode import QRRecord
from app.db.session import SessionLocal

def create_test_data():
    db = SessionLocal()

    # 🔹 Create a test Car
    new_car = Car(
        user_id=1,  # Make sure user_id=1 exists in your users table
        car_number="HR26DK8338",
        model="Honda City",
        year=2022
    )
    db.add(new_car)
    db.commit()
    db.refresh(new_car)
    print(f"✅ New Car Created: ID={new_car.id}, Car Number={new_car.car_number}")

    # 🔹 Create a QR Code linked to this Car
    new_qr = QRRecord(
        code="QR001235",
        car_id=new_car.id,
        is_printed=True,
        is_activated=True,
        activation_date=datetime.utcnow(),
        mobile_number="8095242402"
    )
    db.add(new_qr)
    db.commit()
    print(f"✅ QR Code Created: Code={new_qr.code}, Linked to Car ID={new_qr.car_id}")

    db.close()

if __name__ == "__main__":
    create_test_data()

