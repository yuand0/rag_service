from fastapi import APIRouter
from app.services.cpp_bridge import BACKEND

router = APIRouter()

@router.get("/health")
def health():
    return {"code": 0, "data": {"status": "ok", "cpp_backend": BACKEND}, "message": ""}