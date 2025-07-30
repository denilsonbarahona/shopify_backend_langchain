from typing import Dict, Any
from lib.memory.memory_manager import MemoryManager
from lib.validators import aimessage_to_json
import logging
import time

logger = logging.getLogger(__name__)

class ChatHistoryService:
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.checkpointer = MemoryManager(redis_url=redis_url).get_checkpointer()
    
    def _format_message(self, message) -> Dict[str, Any] | None:
        """Formatea un mensaje para el frontend."""
        class_name = message.__class__.__name__
        # Solo procesar mensajes de usuario y asistente
        if class_name not in ['HumanMessage', 'AIMessage']:
            return None
        
        content = getattr(message, 'content', str(message))
        
        # Filtrar mensajes con contenido vacío
        if not content or content.strip() == "":
            return None
        

        message_id = f"{class_name.lower()}_{int(time.time() * 1000)}"
        
        if class_name == 'HumanMessage':
            formatted_content = {
                "reply": content,
                "type": None,
                "data": None
            }
        else:
            try:
                
                parsed_content = aimessage_to_json(content)
                if isinstance(parsed_content, dict) and "reply" in parsed_content:
                    formatted_content = parsed_content
                else:
                    # Si no es JSON válido, crear estructura simple
                    formatted_content = {
                        "reply": content,
                        "type": None,
                        "data": None
                    }
            except Exception as e:
                # Si no es JSON válido, crear estructura simple
                print('error when parsing json', e)
                formatted_content = {
                    "reply": content,
                    "type": None,
                    "data": None
                }
            
        return {
            "id": message_id,
            "role": "user" if class_name == 'HumanMessage' else "assistant",
            "content": formatted_content,
            "timestamp": getattr(message, 'additional_kwargs', {}).get('timestamp') or time.time()
        }
    
    def get_chat_history(self, thread_id: str) -> Dict[str, Any]:
        """Recupera el historial de chat desde Redis."""
        try:
            thread_state = self.checkpointer.get({"configurable": {"thread_id": thread_id}})
            
            if not thread_state:
                return self._create_empty_response(thread_id, "No se encontró historial")
            
            # Extraer y filtrar mensajes
            raw_messages = thread_state.get('channel_values', {}).get("messages", [])
            print(raw_messages, 'raw_messages denilson raw_messages')
            formatted_messages = [msg for msg in map(self._format_message, raw_messages) if msg]
            
            logger.info(f"Recuperados {len(formatted_messages)} mensajes válidos de {len(raw_messages)} totales")
            
            return {
                "thread_id": thread_id,
                "messages": formatted_messages,
                "total_messages": len(formatted_messages),
                "message": "Historial recuperado exitosamente"
            }
            
        except Exception as e:
            logger.error(f"Error recuperando historial para {thread_id}: {e}")
            return self._create_empty_response(thread_id, f"Error: {str(e)}")
    
    def _create_empty_response(self, thread_id: str, message: str) -> Dict[str, Any]:
        """Crea una respuesta vacía."""
        return {
            "thread_id": thread_id,
            "messages": [],
            "total_messages": 0,
            "message": message
        }