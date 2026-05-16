from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import qrcode as qrcode_lib
from PIL import Image, ImageDraw, ImageFont
import os
from uuid import uuid4
import zipfile
from datetime import datetime

from app.db import SessionLocal
from app.models.qrcode import QRRecord
from app.core.logger import logger

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/generate-zip")
def generate_qr_zip(count: int = 10, db: Session = Depends(get_db)):
    logger.info(f"QR zip generation requested: count={count}")
    
    output_dir = "/tmp/qrs"
    zip_path = "/tmp/labeled_qrs.zip"
    qr_codes = []

    try:
        os.makedirs(output_dir, exist_ok=True)
        logger.info(f"Output directory created: {output_dir}")
    except Exception as e:
        logger.error(f"Failed to create output directory: {e}")
        raise

    for _ in range(count):
        code = f"TAPIFY-{str(uuid4())[:8].upper()}"
        url = f"https://yourdomain.com/activate/{code}"
        img = qrcode_lib.make(url).convert("RGB")

        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()
        text = code

        # Use textbbox instead of deprecated textsize
        bbox = draw.textbbox((0, 0), text, font=font)
        textwidth = bbox[2] - bbox[0]
        textheight = bbox[3] - bbox[1]
        img_width, img_height = img.size

        new_img = Image.new("RGB", (img_width, img_height + 30), "white")
        new_img.paste(img, (0, 0))

        # Draw the label text centered
        draw = ImageDraw.Draw(new_img)
        draw.text(((img_width - textwidth) / 2, img_height + 5), text, font=font, fill="black")

        img_path = os.path.join(output_dir, f"{code}.png")
        try:
            new_img.save(img_path)
            logger.info(f"QR image saved: {img_path}")
        except Exception as e:
            logger.error(f"Error saving QR image for code={code}: {e}")
            continue

        qr_codes.append(img_path)

        # Save QR record to database
        qr_record = QRRecord(
            code=code,
            user_id=None,
            is_activated=False,
            is_printed=True,
            created_at=datetime.utcnow()
        )
        db.add(qr_record)
        logger.info(f"QR record added to DB: {code}")

    db.commit()
    logger.info(f"Committed {count} QR records to the database")

    try:
        with zipfile.ZipFile(zip_path, "w") as zipf:
            for path in qr_codes:
                zipf.write(path, os.path.basename(path))
                logger.info(f"Added {path} to zip")
    except Exception as e:
        logger.error(f"Error creating ZIP file: {e}")
        raise

    logger.info(f"QR ZIP file created successfully: {zip_path}")
    return FileResponse(zip_path, media_type="application/zip", filename="labeled_qr_codes.zip")
