"""(extra) Cliente enviou o PDF do boleto: extrair a linha digitável (pypdf) e marcar o pedido como pago.

TODO (extra, só depois do resto passar nos testes):
    import base64, io, re
    from pypdf import PdfReader
    from app.tools.api_tools import marcar_boleto_pago   # função comum, NÃO é tool do LLM

    texto = "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(base64.b64decode(anexo.base64))).pages)
    achar a linha digitável com regex (5 grupos: "23793.38128 60000.000003 00000.000400 1 99990000039990")
    r = marcar_boleto_pago(linha)  → ok / boleto_nao_encontrado (404) / ja_pago (409)
"""
from app.state import Estado


def boleto(estado: Estado) -> dict:
    return {
        "resposta": "Recebi o seu boleto! A leitura automática ainda está em construção; um atendente vai conferir o pagamento.",
        "fontes": [],
    }
