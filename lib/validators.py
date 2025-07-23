from fastapi import HTTPException
from typing import Optional

def validate_chat_history_params(thread_id: Optional[str], session_id: Optional[str]) -> str:
    """Valida y construye el thread_id a partir de los parámetros."""
    if not thread_id and not session_id:
        raise HTTPException(
            status_code=400, 
            detail="Se requiere thread_id o session_id"
        )
    
    return thread_id or session_id

def validate_shop_active(shop_record) -> None:
    """Valida que la tienda esté activa."""
    if not shop_record:
        raise HTTPException(status_code=401, detail="Shop no activa") 