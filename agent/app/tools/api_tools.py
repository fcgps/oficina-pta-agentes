"""As ferramentas (tools) que o modelo pode chamar.

O modelo escolhe a tool lendo o NOME, a DOCSTRING e os PARÂMETROS — por isso eles estão bem descritos.
As tools NÃO acessam o banco: chamam a API da loja (http://localhost:3000/docs).

Cada tool devolve o JSON da API mais o campo "fonte" (ex.: "api/pedidos/123"),
que o nó pedido_estoque usa para preencher ChatResponse.fontes.

⚠️ A tool do boleto NÃO entra na lista TOOLS_LEITURA: o LLM nunca pode marcar um pedido
como pago. Só o nó boleto a chama, em código, depois de ler um PDF.
"""
from langchain.tools import tool

from app.api_client import api_get, api_post


@tool
def consultar_estoque(
    produto: str | None = None,
    marca: str | None = None,
    cor: str | None = None,
    tamanho: str | None = None,
    estampa: str | None = None,
) -> dict:
    """Consulta o estoque da loja: quantidade disponível e preço de cada variação de peça.

    Todos os filtros são opcionais e a busca é parcial (não diferencia maiúsculas).
    Use só os filtros que o cliente mencionou, com palavras simples:
        produto: tipo de peça, ex. "camisa", "camiseta", "calça jeans", "moletom"
        marca:   ex. "Diesel", "Nike"
        cor:     ex. "azul", "preta", "branca"
        tamanho: ex. "P", "M", "G", "GG", "38"
        estampa: detalhe da estampa, ex. "símbolo preto", "lisa", "logo"
    Itens com quantidade 0 estão ESGOTADOS. O preço está em reais.
    """
    filtros = {"produto": produto, "marca": marca, "cor": cor, "tamanho": tamanho, "estampa": estampa}
    resultado = api_get("/api/estoque", filtros)
    resultado["fonte"] = "api/estoque"
    return resultado


@tool
def consultar_pedido(numero: int) -> dict:
    """Consulta um pedido pelo número (ex.: 123): status do pagamento (pago | pendente),
    status da entrega (entregue | nao_entregue), datas, valor total e itens.

    Se o pedido não existir, a resposta traz "erro" — nesse caso diga ao cliente
    que o pedido não foi encontrado, sem inventar nada.
    """
    resultado = api_get(f"/api/pedidos/{numero}")
    resultado["fonte"] = f"api/pedidos/{numero}"
    return resultado


# Ferramentas que o LLM pode usar (somente leitura).
TOOLS_LEITURA = [consultar_estoque, consultar_pedido]


def marcar_boleto_pago(boleto_codigo: str, data_pagamento: str | None = None) -> dict:
    """(extra) Marca como pago o pedido do boleto. Função comum, NÃO é tool do LLM: só o nó boleto chama."""
    corpo = {"boleto_codigo": boleto_codigo}
    if data_pagamento:
        corpo["data_pagamento"] = data_pagamento
    return api_post("/api/pedidos/boleto/pagar", corpo)
