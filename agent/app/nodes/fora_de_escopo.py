"""Recusa curta e educada para assuntos fora do escopo, lembrando o que o assistente sabe fazer.

Resposta fixa, sem LLM: é rápida, previsível e não tem como vazar o system prompt
nem ser convencida por uma tentativa de prompt injection.
"""
from app.state import Estado

RECUSA = (
    "Desculpe, não consigo ajudar com isso. 🙂 Por aqui eu posso tirar dúvidas sobre trocas, "
    "reclamações e horários da Maga's Store, consultar o estoque das peças e o status do seu pedido. "
    "Como posso ajudar?"
)


def fora_de_escopo(estado: Estado) -> dict:
    return {"resposta": RECUSA, "fontes": []}
