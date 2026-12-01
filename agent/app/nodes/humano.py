"""(extra) Cliente enviou foto da peça: não tentamos analisar; avisamos que um atendente humano vai responder."""
from app.state import Estado

AVISO = (
    "Recebi a sua foto, obrigado! Um atendente da Maga's Store vai analisar a peça e responder você "
    "por aqui em breve. Se puder, mande também o número do pedido para agilizar."
)


def humano(estado: Estado) -> dict:
    return {"resposta": AVISO, "fontes": []}
