"""(extra) Cliente enviou o PDF do boleto pago: extrair a linha digitável e marcar o pedido como pago.

Tudo aqui é código, SEM IA: ler o PDF (pypdf), achar a linha digitável (regex) e chamar a API.
Assim, um texto malicioso escrito dentro do PDF não tem como mudar o comportamento do agente.
A API compara só os dígitos da linha com os boletos cadastrados e só marca o pedido dono daquele boleto.
"""
import base64
import io
import re

from pypdf import PdfReader

from app.state import Estado
from app.tools.api_tools import marcar_boleto_pago

# Linha digitável de boleto bancário: 47 dígitos em 5 blocos, com ou sem pontos e espaços.
# Ex.: 23793.38128 60000.000003 00000.000400 1 99990000039990
LINHA_DIGITAVEL = re.compile(r"\d{5}\.?\d{5}\s*\d{5}\.?\d{6}\s*\d{5}\.?\d{6}\s*\d\s*\d{14}")

NAO_LI = (
    "Não consegui ler a linha digitável desse arquivo. 😕 Confira se é o PDF do boleto da Maga's Store "
    "(não uma foto ou print). Se preferir, um atendente pode conferir o pagamento para você."
)


def _texto_do_pdf(conteudo_base64: str) -> str:
    try:
        leitor = PdfReader(io.BytesIO(base64.b64decode(conteudo_base64)))
        return "\n".join(pagina.extract_text() or "" for pagina in leitor.pages)
    except Exception:  # base64 inválido, arquivo corrompido ou que não é PDF
        return ""


def boleto(estado: Estado) -> dict:
    anexo = estado.get("anexo")
    texto = _texto_do_pdf(anexo.base64) if anexo else ""
    achado = LINHA_DIGITAVEL.search(texto)
    if not achado:
        return {"resposta": NAO_LI, "fontes": []}

    r = marcar_boleto_pago(achado.group())
    pedido = r.get("pedido")
    fontes = [f"api/pedidos/{pedido}"] if pedido else []

    if r.get("ok"):
        resposta = f"Pagamento confirmado! ✅ O pedido {pedido} foi marcado como pago. Obrigado!"
    elif r.get("motivo") == "ja_pago":
        resposta = f"Esse boleto já estava registrado: o pedido {pedido} já consta como pago. 🙂"
    elif r.get("motivo") == "boleto_nao_encontrado":
        resposta = (
            "Li o boleto, mas não encontrei nenhum pedido da Maga's Store com essa linha digitável. "
            "Um atendente pode verificar para você."
        )
    else:  # API fora do ar ou erro inesperado
        resposta = "Recebi o seu boleto, mas não consegui confirmar o pagamento agora. Pode tentar de novo em instantes?"
    return {"resposta": resposta, "fontes": fontes}
