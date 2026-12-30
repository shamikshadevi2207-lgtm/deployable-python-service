import logging
import os
from typing import Dict

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

SERVICE_NAME = os.getenv("SERVICE_NAME", "Deployable Python Service")
API_KEY = os.getenv("API_KEY", "")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("deployable_service")

app = FastAPI(title=SERVICE_NAME, version="1.0.0", description="A container-ready demo REST API")

class ItemCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80, examples=["Keyboard"])
    description: str = Field(default="", max_length=250)
    price: float = Field(gt=0, le=100000)
    quantity: int = Field(ge=0, le=100000)

class Item(ItemCreate):
    id: int

items: Dict[int, Item] = {}
next_id = 1

async def verify_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """Enable simple API-key checking only when API_KEY is configured."""
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")

@app.exception_handler(Exception)
async def unexpected_error_handler(request, exc: Exception):
    logger.exception("Unhandled error for %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

@app.get("/", tags=["General"])
def home():
    return {"message": SERVICE_NAME, "docs": "/docs", "health": "/health"}

@app.get("/health", tags=["General"])
def health():
    return {"status": "healthy", "service": SERVICE_NAME}

@app.get("/items", response_model=list[Item], tags=["Items"], dependencies=[Depends(verify_api_key)])
def list_items():
    return list(items.values())

@app.post("/items", response_model=Item, status_code=status.HTTP_201_CREATED, tags=["Items"], dependencies=[Depends(verify_api_key)])
def create_item(data: ItemCreate):
    global next_id
    item = Item(id=next_id, **data.model_dump())
    items[next_id] = item
    next_id += 1
    logger.info("Created item id=%s", item.id)
    return item

@app.get("/items/{item_id}", response_model=Item, tags=["Items"], dependencies=[Depends(verify_api_key)])
def get_item(item_id: int):
    item = items.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@app.put("/items/{item_id}", response_model=Item, tags=["Items"], dependencies=[Depends(verify_api_key)])
def update_item(item_id: int, data: ItemCreate):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    item = Item(id=item_id, **data.model_dump())
    items[item_id] = item
    logger.info("Updated item id=%s", item_id)
    return item

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Items"], dependencies=[Depends(verify_api_key)])
def delete_item(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    del items[item_id]
    logger.info("Deleted item id=%s", item_id)
    return None
