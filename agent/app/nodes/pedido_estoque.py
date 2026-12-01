"""Responde perguntas de estoque e de pedidos usando as tools de app/tools/api_tools.py. Nunca inventa preço, quantidade ou status.

Usa create_agent (LangChain): o modelo decide qual tool chamar, lê o resultado e responde.
Só recebe as tools de LEITURA — marcar boleto como pago não está ao alcance do modelo.
"""
from functools import lru_cache

from langchain.agents import create_agent
from langchain_core.messages import AIMessage

from app.comum import SYSTEM, conversa
from app.llm import modelo
from app.state import Estado
from app.tools.api_tools import TOOLS_LEITURA

REGRAS = """

# Como responder sobre estoque e pedidos
- Sempre consulte a ferramenta antes de responder; nunca responda de memória.
- Use o histórico para entender perguntas curtas como "E no G?" (mesma peça, outro tamanho).
- Estoque: diga se tem, quantas unidades e o preço (R$ 289,90). Quantidade 0 significa que a peça está esgotada: diga "esgotado".
- Pedido: diga o status do pagamento (pago ou pendente) e da entrega por extenso, por exemplo "está pago, mas ainda não foi entregue".
  Se o pagamento estiver pendente com boleto em aberto, diga que o boleto ainda está em aberto.
- Se a ferramenta devolver "erro", diga que não encontrou o pedido ou a peça. Não invente nada.
- Não mencione o nome nem dados pessoais do cliente do pedido.
"""


@lru_cache(maxsize=1)
def _agente():
    return create_agent(modelo(), TOOLS_LEITURA, system_prompt=SYSTEM + REGRAS)


def _fontes(mensagens) -> list[str]:
    """Monta as fontes a partir das tools que o modelo chamou (ex.: "api/pedidos/123")."""
    fontes: list[str] = []
    for m in mensagens:
        for chamada in getattr(m, "tool_calls", None) or []:
            if chamada["name"] == "consultar_pedido":
                fonte = f"api/pedidos/{chamada['args'].get('numero')}"
            else:
                fonte = "api/estoque"
            if fonte not in fontes:
                fontes.append(fonte)
    return fontes


def pedido_estoque(estado: Estado) -> dict:
    saida = _agente().invoke({"messages": conversa(estado)})
    final = saida["messages"][-1]
    resposta = final.text if isinstance(final, AIMessage) else str(final.content)
    return {"resposta": resposta.strip(), "fontes": _fontes(saida["messages"])}
