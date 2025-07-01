from pydantic import BaseModel
from typing import Optional, Literal, Any
from langchain_core.output_parsers import PydanticOutputParser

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