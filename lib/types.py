from pydantic import BaseModel
from typing import Optional, Literal, Any, TypedDict, List, Dict
from langchain_core.output_parsers import PydanticOutputParser
from lib.memory.memory_manager import MemoryManager
import logging

logger = logging.getLogger(__name__)

class ChatRequest(BaseModel):
    session_id: str
    message: str
    thread_id: Optional[str] = None

class ProductResponse(BaseModel):
    id: int
    name: str
    description: str
    price: str

""" class ChatResponse(BaseModel):
    reply: str
    type: Optional[Literal[
        "Products_List",
        "Products_Detail",
        "Order_Detail",
        "Order_List"
    ]] = None
    data: list[ProductResponse] | ProductResponse | None = None
 """

class ChatResponse(BaseModel):
    reply: str
    type: str | None = None
    data: list[ProductResponse] | ProductResponse | Any | None = None


parser = PydanticOutputParser(pydantic_object=ChatResponse)

class CartLineItem(TypedDict):
    merchandiseId: str
    quantity: int

class CartItemUpdate(TypedDict):
    id: str
    quantity: int

class ChatHistoryRequest(BaseModel):
    thread_id: Optional[str] = None
    session_id: Optional[str] = None
    shop: str

class ChatHistoryResponse(BaseModel):
    thread_id: str
    messages: List[Dict[str, Any]]
    total_messages: int
    message: str