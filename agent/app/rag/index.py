"""Índice da FAQ para o RAG.

1. Carrega data/faq/*.md e divide cada arquivo por pergunta (cabeçalhos "##"),
   guardando em metadata["fonte"] o arquivo de origem (ex.: "faq/trocas.md").
2. Busca por palavras-chave: o provedor do modelo (Anthropic) não oferece embeddings,
   e a FAQ é pequena (16 perguntas), então comparar palavras resolve bem e não gasta a chave.
   Palavras do título da pergunta valem o dobro.

    from app.rag.index import buscar
    for doc in buscar("Qual o prazo para trocar?"):
        print(doc.metadata["fonte"], doc.page_content)
"""
import re
import unicodedata
from functools import lru_cache

from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter

from app import config

_STOPWORDS = {
    "que", "qual", "quais", "como", "para", "com", "uma", "uns", "umas", "por", "dos", "das", "nos", "nas",
    "vocês", "voces", "você", "voce", "meu", "minha", "isso", "esse", "essa", "este", "esta", "tem", "ter",
    "sou", "foi", "ser", "mais", "sem", "pelo", "pela", "não", "nao", "sim", "faço", "faco", "fazer", "posso",
}


def _sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def _radicais(texto: str) -> set[str]:
    """Palavras relevantes reduzidas aos 5 primeiros caracteres ("trocar", "troca", "trocas" → "troca")."""
    palavras = re.findall(r"[a-z0-9]+", _sem_acento(texto.lower()))
    return {p[:5] for p in palavras if (len(p) >= 3 or p.isdigit()) and p not in _STOPWORDS}


@lru_cache(maxsize=1)
def carregar() -> list[Document]:
    divisor = MarkdownHeaderTextSplitter([("#", "tema"), ("##", "pergunta")])
    docs: list[Document] = []
    for arquivo in sorted(config.FAQ_DIR.glob("*.md")):
        for trecho in divisor.split_text(arquivo.read_text(encoding="utf-8")):
            pergunta = trecho.metadata.get("pergunta")
            if not pergunta:  # pula a introdução do arquivo
                continue
            docs.append(Document(
                page_content=f"{pergunta}\n{trecho.page_content}",
                metadata={"fonte": f"faq/{arquivo.name}", "tema": trecho.metadata.get("tema", ""), "pergunta": pergunta},
            ))
    return docs


def buscar(pergunta: str, k: int = 3) -> list[Document]:
    """Devolve os até k trechos mais parecidos com a pergunta, cada um com metadata["fonte"]."""
    alvo = _radicais(pergunta)
    pontuados = []
    for doc in carregar():
        titulo = _radicais(doc.metadata["pergunta"] + " " + doc.metadata["tema"])
        corpo = _radicais(doc.page_content)
        pontos = 2 * len(alvo & titulo) + len(alvo & corpo)
        if pontos:
            pontuados.append((pontos, doc))
    pontuados.sort(key=lambda par: par[0], reverse=True)
    return [doc for _, doc in pontuados[:k]]
