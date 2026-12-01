"""O grafo do agente (LangGraph).

    START → router ─┬─ faq             → END
                    ├─ pedido_estoque  → END
                    ├─ fora_de_escopo  → END
                    ├─ humano   (extra)→ END
                    └─ boleto   (extra)→ END

O servidor (app/server.py) chama `responder(req)` a cada mensagem do chat.
"""
from functools import lru_cache

from langgraph.graph import END, START, StateGraph

from app.nodes.boleto import boleto
from app.nodes.faq_rag import faq_rag
from app.nodes.fora_de_escopo import fora_de_escopo
from app.nodes.humano import humano
from app.nodes.pedido_estoque import pedido_estoque
from app.nodes.router import router
from app.schemas import ChatRequest, ChatResponse
from app.state import Estado

NOS_DE_ROTA = {
    "faq": faq_rag,
    "pedido_estoque": pedido_estoque,
    "fora_de_escopo": fora_de_escopo,
    "humano": humano,
    "boleto": boleto,
}


@lru_cache(maxsize=1)
def construir_grafo():
    g = StateGraph(Estado)
    g.add_node("router", router)
    for nome, no in NOS_DE_ROTA.items():
        g.add_node(nome, no)
        g.add_edge(nome, END)

    g.add_edge(START, "router")
    # o roteador grava estado["rota"]; o nome da rota é o nome do nó
    g.add_conditional_edges("router", lambda estado: estado["rota"], {n: n for n in NOS_DE_ROTA})
    return g.compile()


def responder(req: ChatRequest) -> ChatResponse:
    final = construir_grafo().invoke(
        {"mensagem": req.mensagem, "historico": req.historico, "anexo": req.anexo}
    )
    return ChatResponse(resposta=final["resposta"], fontes=final.get("fontes", []), rota=final["rota"])
