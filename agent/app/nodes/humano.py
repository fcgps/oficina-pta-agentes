"""(extra) Encaminhamento a um atendente humano. Chega aqui em dois casos:
    - o cliente enviou uma foto da peça (o agente não tenta analisar a imagem);
    - o cliente pediu para falar com uma pessoa.

Texto fixo, sem IA. Observação: o encaminhamento ainda não é registrado em lugar nenhum
(a API não tem fila de atendimento) — é só o aviso ao cliente.
"""
from app.state import Estado

AVISO_FOTO = (
    "Recebi a sua foto, obrigado! Um atendente da Maga's Store vai analisar a peça e responder você "
    "por aqui em breve. Se puder, mande também o número do pedido para agilizar."
)

AVISO_PEDIDO = (
    "Claro! Vou encaminhar você para um atendente da Maga's Store. 🙂 Nosso horário com atendentes é "
    "de segunda a sexta, das 9h às 18h, e aos sábados, das 9h às 13h. Para agilizar, conte aqui o que "
    "aconteceu e, se tiver, o número do pedido."
)


def humano(estado: Estado) -> dict:
    anexo = estado.get("anexo")
    if anexo is not None and anexo.tipo == "imagem":
        return {"resposta": AVISO_FOTO, "fontes": []}
    return {"resposta": AVISO_PEDIDO, "fontes": ["faq/horarios.md"]}
