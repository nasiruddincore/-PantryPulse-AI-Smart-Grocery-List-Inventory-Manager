import re
from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

app = FastAPI(title="Grocery Ingest Service", version="1.0.0")


class ParsedItem(BaseModel):
    name: str
    qty: float
    unit: str
    price: float


class BarcodeResponse(BaseModel):
    barcode: str
    name: str
    unit: str
    category: str
    found: bool


BARCODE_CATALOG: dict[str, dict[str, str]] = {
    "8901262010017": {"name": "Amul Taaza Milk", "unit": "L", "category": "Dairy"},
    "8901719110018": {"name": "Parle-G Biscuits", "unit": "PACK", "category": "Snacks"},
    "8901058851234": {"name": "Maggi 2-Minute Noodles", "unit": "PACK", "category": "Pantry"},
}


def parse_receipt_lines(lines: list[str]) -> list[ParsedItem]:
    pattern = re.compile(
        r"^(?P<name>.+?)\s+(?P<qty>\d+(?:\.\d+)?)\s*(?P<unit>kg|g|l|ml|pack|pcs|piece)?\s+(?P<price>\d+(?:\.\d+)?)$",
        re.IGNORECASE,
    )
    unit_map = {
        "kg": "KG",
        "g": "G",
        "l": "L",
        "ml": "ML",
        "pack": "PACK",
        "pcs": "PIECE",
        "piece": "PIECE",
    }
    parsed: list[ParsedItem] = []

    for line in lines:
        match = pattern.match(line.strip())
        if match:
            raw_unit = (match.group("unit") or "piece").lower()
            parsed.append(
                ParsedItem(
                    name=match.group("name").strip(),
                    qty=float(match.group("qty")),
                    unit=unit_map.get(raw_unit, "PIECE"),
                    price=float(match.group("price")),
                )
            )
    return parsed


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ocr/receipt")
async def ocr_receipt(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing uploaded file")

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    # Replace this sample extraction block with Tesseract/PaddleOCR + NER in production
    sample_lines = [
        "Amul Milk 1 L 64.00",
        "Tomato 1 KG 32.00",
        "Parle-G 1 PACK 10.00",
    ]
    items = parse_receipt_lines(sample_lines)
    return {"filename": file.filename, "items": [item.model_dump() for item in items]}


@app.get("/barcode/{code}", response_model=BarcodeResponse)
def lookup_barcode(code: str):
    cleaned = re.sub(r"\D", "", code)
    if len(cleaned) < 8:
        raise HTTPException(status_code=400, detail="Invalid barcode format")

    if cleaned in BARCODE_CATALOG:
        entry = BARCODE_CATALOG[cleaned]
        return BarcodeResponse(barcode=cleaned, found=True, **entry)

    if cleaned.startswith("890"):
        return BarcodeResponse(
            barcode=cleaned,
            name="Indian Retail Item",
            unit="PACK",
            category="General",
            found=False,
        )

    return BarcodeResponse(
        barcode=cleaned,
        name="Unknown Item",
        unit="PIECE",
        category="Misc",
        found=False,
    )