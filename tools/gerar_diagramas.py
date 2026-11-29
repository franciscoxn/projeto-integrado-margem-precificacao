#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera os diagramas do projeto (Graphviz): modelo conceitual e DER logico.
Uso: python tools/gerar_diagramas.py   (requer Graphviz instalado: comando `dot`)
Saida: docs/img/*.png e database/modelos/*.dot"""
import os
import subprocess

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
IMG = os.path.join(RAIZ, "docs", "img")
DOT = os.path.join(RAIZ, "database", "modelos")
os.makedirs(IMG, exist_ok=True)
os.makedirs(DOT, exist_ok=True)

COR_ENT, COR_CAB, COR_REL = "#FFFFFF", "#1F4E79", "#FFF2CC"

# ------------------------------------------------------------------ LOGICO
TABELAS = {
    "categoria": [("PK", "id_categoria", "INTEGER"), ("", "nome", "VARCHAR(60)"), ("", "margem_meta_pct", "NUMERIC(5,2)")],
    "fornecedor": [("PK", "id_fornecedor", "INTEGER"), ("", "razao_social", "VARCHAR(120)"), ("", "cnpj", "VARCHAR(18)"),
                   ("", "cidade / uf", "VARCHAR"), ("", "ativo", "BOOLEAN")],
    "produto": [("PK", "id_produto", "INTEGER"), ("FK", "id_categoria", "INTEGER"), ("", "sku", "VARCHAR(20)"),
                ("", "nome", "VARCHAR(120)"), ("", "unidade_medida", "VARCHAR(5)"), ("", "ativo", "BOOLEAN"),
                ("", "data_cadastro", "DATE")],
    "compra": [("PK", "id_compra", "INTEGER"), ("FK", "id_fornecedor", "INTEGER"), ("", "numero_nota", "VARCHAR(20)"),
               ("", "data_compra", "DATE")],
    "item_compra": [("PK", "id_item_compra", "INTEGER"), ("FK", "id_compra", "INTEGER"), ("FK", "id_produto", "INTEGER"),
                    ("", "quantidade", "NUMERIC(10,3)"), ("", "custo_unitario", "NUMERIC(12,2)")],
    "historico_preco": [("PK", "id_historico_preco", "INTEGER"), ("FK", "id_produto", "INTEGER"),
                        ("", "preco_venda", "NUMERIC(12,2)"), ("", "data_inicio", "DATE"), ("", "data_fim", "DATE"),
                        ("", "motivo", "VARCHAR(40)")],
    "promocao": [("PK", "id_promocao", "INTEGER"), ("", "nome", "VARCHAR(80)"), ("", "percentual_desconto", "NUMERIC(5,2)"),
                 ("", "data_inicio", "DATE"), ("", "data_fim", "DATE")],
    "promocao_produto": [("PK,FK", "id_promocao", "INTEGER"), ("PK,FK", "id_produto", "INTEGER")],
    "forma_pagamento": [("PK", "id_forma_pagamento", "INTEGER"), ("", "descricao", "VARCHAR(40)")],
    "venda": [("PK", "id_venda", "INTEGER"), ("FK", "id_forma_pagamento", "INTEGER"), ("", "data_hora", "TIMESTAMP")],
    "item_venda": [("PK", "id_item_venda", "INTEGER"), ("FK", "id_venda", "INTEGER"), ("FK", "id_produto", "INTEGER"),
                   ("FK", "id_promocao", "INTEGER (nulo)"), ("", "quantidade", "NUMERIC(10,3)"),
                   ("", "preco_unitario_tabela", "NUMERIC(12,2)"), ("", "desconto_unitario", "NUMERIC(12,2)"),
                   ("", "custo_unitario", "NUMERIC(12,2)")],
}
# (pai, filho, extremidade do pai, extremidade do filho)
REL_LOGICO = [
    ("categoria", "produto", "teetee", "crowodot"),
    ("fornecedor", "compra", "teetee", "crowodot"),
    ("compra", "item_compra", "teetee", "crow"),
    ("produto", "item_compra", "teetee", "crowodot"),
    ("produto", "historico_preco", "teetee", "crow"),
    ("promocao", "promocao_produto", "teetee", "crowodot"),
    ("produto", "promocao_produto", "teetee", "crowodot"),
    ("forma_pagamento", "venda", "teetee", "crowodot"),
    ("venda", "item_venda", "teetee", "crow"),
    ("produto", "item_venda", "teetee", "crowodot"),
    ("promocao", "item_venda", "teeodot", "crowodot"),
]


def no_tabela(nome, colunas):
    linhas = "".join(
        f'<TR><TD ALIGN="LEFT" WIDTH="34">{('<B>' + k + '</B>') if k else ' '}</TD><TD ALIGN="LEFT">{n}</TD>'
        f'<TD ALIGN="LEFT"><FONT COLOR="#666666">{t}</FONT></TD></TR>' for k, n, t in colunas)
    return (f'  {nome} [shape=plaintext, label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" BGCOLOR="{COR_ENT}">'
            f'<TR><TD COLSPAN="3" BGCOLOR="{COR_CAB}"><FONT COLOR="white"><B>{nome}</B></FONT></TD></TR>{linhas}</TABLE>>];')


def dot_logico():
    s = ['digraph DER_Logico {', '  graph [rankdir=LR, splines=true, nodesep=0.5, ranksep=1.1, fontname="Helvetica", pad=0.3];',
         '  node [fontname="Helvetica", fontsize=11]; edge [dir=both, color="#444444"];']
    s += [no_tabela(n, c) for n, c in TABELAS.items()]
    for pai, filho, a, b in REL_LOGICO:
        s.append(f'  {pai} -> {filho} [arrowtail={a}, arrowhead={b}];')
    s.append('}')
    return "\n".join(s)


# --------------------------------------------------------------- CONCEITUAL
def ent(nome, attrs):
    corpo = "".join(f'<TR><TD ALIGN="LEFT">{a}</TD></TR>' for a in attrs)
    return (f'  "{nome}" [shape=plaintext, label=<<TABLE BORDER="2" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4">'
            f'<TR><TD BGCOLOR="#DDEBF7"><B>{nome.upper()}</B></TD></TR>{corpo}</TABLE>>];')


def rel(rid, texto):
    return f'  {rid} [shape=diamond, style=filled, fillcolor="{COR_REL}", label="{texto}", fontsize=12, width=1.6, height=0.9];'


def dot_conceitual():
    s = ['digraph Conceitual {', '  graph [rankdir=TB, splines=true, nodesep=0.5, ranksep=0.7, fontname="Helvetica", pad=0.3];',
         '  node [fontname="Helvetica", fontsize=14]; edge [fontname="Helvetica", fontsize=14, arrowhead=none];']
    s += [
        ent("Categoria", ["nome", "margem meta (%)"]),
        ent("Fornecedor", ["razão social", "CNPJ", "cidade / UF"]),
        ent("Produto", ["SKU", "nome", "unidade de medida"]),
        ent("Compra", ["nº da nota", "data da compra"]),
        ent("Histórico de Preço", ["preço de venda", "início da vigência", "fim da vigência", "motivo"]),
        ent("Promoção", ["nome", "% de desconto", "início", "fim"]),
        ent("Venda", ["data e hora"]),
        ent("Forma de Pagamento", ["descrição"]),
        rel("r1", "pertence a"), rel("r2", "fornece"), rel("r3", "adquire\\n(qtd, custo unit.)"),
        rel("r4", "possui"), rel("r5", "abrange"), rel("r6", "registra\\n(qtd, preço, desconto,\\ncusto unit.)"),
        rel("r7", "é paga com"),
    ]
    s += [
        '  "Produto" -> r1 [label="N"]; r1 -> "Categoria" [label="1"];',
        '  "Fornecedor" -> r2 [label="1"]; r2 -> "Compra" [label="N"];',
        '  "Compra" -> r3 [label="N"]; r3 -> "Produto" [label="N"];',
        '  "Produto" -> r4 [label="1"]; r4 -> "Histórico de Preço" [label="N"];',
        '  "Promoção" -> r5 [label="N"]; r5 -> "Produto" [label="N"];',
        '  "Venda" -> r6 [label="N"]; r6 -> "Produto" [label="N"]; r6 -> "Promoção" [label="0..1", style=dashed];',
        '  "Venda" -> r7 [label="N"]; r7 -> "Forma de Pagamento" [label="1"];',
        '}',
    ]
    return "\n".join(s)


def gera(nome, conteudo):
    caminho_dot = os.path.join(DOT, f"{nome}.dot")
    with open(caminho_dot, "w", encoding="utf-8") as f:
        f.write(conteudo)
    subprocess.run(["dot", "-Tpng", "-Gdpi=130", caminho_dot, "-o", os.path.join(IMG, f"{nome}.png")], check=True)
    print("ok", nome)


if __name__ == "__main__":
    gera("der_logico", dot_logico())
    gera("modelo_conceitual", dot_conceitual())
