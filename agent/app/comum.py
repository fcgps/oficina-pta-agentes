"""Peças compartilhadas pelos nós: o system prompt e a conversão do histórico do chat em mensagens do LangChain."""
from pathlib import Path

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from app.state import Estado

SYSTEM = (Path(__file__).parent / "prompts" / "system.md").read_text(encoding="utf-8")


def conversa(estado: Estado) -> list[BaseMessage]:
    """Histórico do chat + mensagem atual, no formato que o modelo entende."""
    msgs: list[BaseMessage] = [
        HumanMessage(m.conteudo) if m.papel == "usuario" else AIMessage(m.conteudo)
        for m in estado.get("historico", [])
    ]
    msgs.append(HumanMessage(estado.get("mensagem", "")))
    return msgs
