"""O estado que circula pelos nós do grafo.

Quem escreve o quê:
    responder()  → mensagem, historico, anexo        (entrada, vinda do ChatRequest)
    router       → rota
    nó da rota   → resposta, fontes                  (saída, vira o ChatResponse)
"""
from typing import TypedDict

from app.schemas import Anexo, MensagemHistorico, Rota


class Estado(TypedDict, total=False):
    # entrada
    mensagem: str
    historico: list[MensagemHistorico]
    anexo: Anexo | None
    # decisão do roteador
    rota: Rota
    # saída
    resposta: str
    fontes: list[str]
