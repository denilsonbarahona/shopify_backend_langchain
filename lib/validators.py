from fastapi import HTTPException
from typing import Optional
from lib.memory.memory_manager import MemoryManager
from lib.types import ChatResponse, format_instructions
import logging
import json
import re
from typing import Dict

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



def aimessage_to_json(content: str):
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', content, re.DOTALL)
        
        if json_match:
            json_str = json_match.group(1)
        else:
            # Si no está envuelto en markdown, usar el content directamente
            json_str = content
        
        # Parsear el JSON
        parsed_json = json.loads(json_str)
        
        return parsed_json
  
