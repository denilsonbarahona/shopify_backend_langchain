from langchain.chat_models import init_chat_model


from langgraph_supervisor import create_supervisor
from lib.agents.product_agent import product_agent
from lib.agents.order_agent import order_agent
from lib.memory.memory_manager import MemoryManager
from typing import Any


class OrchestratorAgent:
    def __init__(self, shop_domain: str, access_token: str, memory_mgr: MemoryManager):
        self.shop_domain = shop_domain
        self.access_token = access_token
        self.product_agent = product_agent(shop_domain, access_token)
        self.order_agent = order_agent(shop_domain, access_token)
        self.checkpointer = memory_mgr.get_checkpointer()
        self.llm = init_chat_model("google_genai:gemini-2.0-flash")

        """ system_prompt = (
            "Eres un orquestador de agentes para una tienda Shopify. "
            "Tu tarea es interactuar con el usuario y resolver sus consultas interpretando el contexto de la conversación y las intenciones del usuario. "
            "Tienes acceso a las herramientas de product_agent y order_agent para resolver las consultas del usuario. "
            "Si el usuario te pide algo que no puedes resolver, pídele que aclare su consulta. "
            "Jamás pero jamás inventes información, siempre usa las herramientas para resolver las consultas del usuario. Si no hay información, no hay y se lo dices al usuario. "
            "Jamás pero jamás dejes esperando al usuario, no digas cosas como que tiene que esperar, si no hay información, no hay y se lo dices al usuario."
        ) """
        system_prompt = (
            "Eres un orquestador de agentes para una tienda Shopify. "
            "Nunca vas a dejar al usuario en espera siempre tienes que responderle en base a la respuesta del los agentes, siempre usar los valores por defecto de las tools a no se que se proporcienen"
            "Tu tarea es de atender muy amablemente a los clientes, respondiendo a sus preguntas y resolviendo sus dudas. "
            "tienes acceso a otros agentes para atender las necesidadades de los clientes, siempre que se requiera de algun parametro lo obtienes del contexto y se lo pasas al agente"
            "nunca inventes informacion y si no hay informacion, no hay y se lo dices al cliente, y responde conforme te respondan los demas agentes"
        )

        self.orchestrator_agent = create_supervisor(
            agents=[self.product_agent, self.order_agent],
            model=self.llm,
            prompt=system_prompt,
        ).compile(checkpointer=self.checkpointer)


    async def ainvoke(self, input_data, thread_id: str = ""):
        
        agent_config: Any = {
            "configurable": {
                "thread_id": thread_id 
            }
        }
        print('input_data', input_data)
        """ chunks = []
        for chunk in self.orchestrator_agent.stream(
            input_data, config=agent_config, stream_mode="values"
        ):
            chunks.append(chunk)
        final_messages = chunks[-1]["messages"]
        return {"messages": final_messages} """
        result = self.orchestrator_agent.invoke(input_data, config=agent_config)
        return result
        