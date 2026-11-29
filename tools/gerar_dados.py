#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador de dados SIMULADOS para o Projeto Integrado - Margem de Lucro e Precificacao.

Os dados NAO sao reais: sao produzidos com parametros plausiveis do varejo
alimentar (custos com deriva inflacionaria, sazonalidade em hortifruti,
promocoes, produtos "isca" com margem baixa). Servem para popular o banco e
alimentar o dashboard. Para usar dados reais do supermercado, basta exportar
as mesmas colunas (ver docs/relatorio-tecnico.md, secao Dicionario de Dados)
e substituir os CSVs de database/data/.

Uso:  python tools/gerar_dados.py
Saida: database/data/*.csv
"""
import csv
import math
import os
import random
from bisect import bisect_right
from collections import defaultdict
from datetime import date, datetime, timedelta

random.seed(2026)

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SAIDA = os.path.join(RAIZ, "database", "data")
os.makedirs(SAIDA, exist_ok=True)

INI, FIM = date(2026, 1, 1), date(2026, 10, 31)

# ---------------------------------------------------------------- cadastros
CATEGORIAS = [  # id, nome, margem_meta_pct
    (1, "Mercearia", 25.0), (2, "Bebidas", 28.0), (3, "Hortifruti", 35.0),
    (4, "Açougue e Frios", 22.0), (5, "Laticínios", 24.0), (6, "Limpeza", 32.0),
    (7, "Higiene e Perfumaria", 36.0), (8, "Padaria e Confeitaria", 40.0),
]
DRIFT_CAT = {1: .008, 2: .006, 3: .0, 4: .010, 5: .007, 6: .005, 7: .004, 8: .006}
PESO_CAT = {1: 1.5, 2: 1.3, 3: 1.2, 4: 1.0, 5: 1.2, 6: .8, 7: .7, 8: 1.1}

FORNECEDORES = [  # id, razao_social, cidade, uf
    (1, "Distribuidora Serra Verde Ltda", "Varginha", "MG"),
    (2, "Atacado Mantiqueira Alimentos Ltda", "Poços de Caldas", "MG"),
    (3, "Bebidas Rio Verde S.A.", "Três Corações", "MG"),
    (4, "Hortifruti Campo Belo Ltda", "Campinas", "SP"),
    (5, "Frigorífico Boa Carne Ltda", "Barretos", "SP"),
    (6, "Laticínios Vale do Sul Ltda", "Pouso Alegre", "MG"),
    (7, "Higiene & Casa Distribuidora Ltda", "São Paulo", "SP"),
    (8, "Panificadora Industrial Trigo Dourado Ltda", "Belo Horizonte", "MG"),
    (9, "Central de Hortaliças Sul de Minas Ltda", "Lavras", "MG"),
    (10, "Comercial Atacado Brasil Ltda", "Campinas", "SP"),
]
FORN_CAT = {1: [1, 2, 10], 2: [2, 3, 10], 3: [4, 9], 4: [5, 6], 5: [2, 6],
            6: [1, 7, 10], 7: [7, 10], 8: [8, 2]}

# nome, categoria, unidade, custo base (jan/2026)
PRODUTOS = [
    ("Arroz Tipo 1 5kg", 1, "un", 22.50), ("Feijão Carioca 1kg", 1, "un", 6.80),
    ("Açúcar Refinado 1kg", 1, "un", 3.60), ("Óleo de Soja 900ml", 1, "un", 6.20),
    ("Macarrão Espaguete 500g", 1, "un", 3.10), ("Café Torrado 500g", 1, "un", 14.50),
    ("Farinha de Trigo 1kg", 1, "un", 4.20), ("Molho de Tomate 340g", 1, "un", 2.30),
    ("Sal Refinado 1kg", 1, "un", 1.80), ("Biscoito Recheado 130g", 1, "un", 2.20),
    ("Refrigerante Cola 2L", 2, "un", 6.50), ("Suco de Uva Integral 1L", 2, "un", 8.90),
    ("Água Mineral 1,5L", 2, "un", 1.60), ("Cerveja Lata 350ml", 2, "un", 2.90),
    ("Energético 250ml", 2, "un", 5.80), ("Chá Gelado 1,5L", 2, "un", 4.70),
    ("Água de Coco 1L", 2, "un", 6.10), ("Refrigerante Guaraná 2L", 2, "un", 5.80),
    ("Banana Prata", 3, "kg", 4.20), ("Tomate", 3, "kg", 5.50),
    ("Batata", 3, "kg", 3.90), ("Cebola", 3, "kg", 3.20),
    ("Alface", 3, "un", 1.90), ("Maçã", 3, "kg", 7.80),
    ("Laranja", 3, "kg", 3.40), ("Cenoura", 3, "kg", 3.10),
    ("Peito de Frango", 4, "kg", 13.50), ("Carne Moída", 4, "kg", 28.00),
    ("Linguiça Toscana", 4, "kg", 18.50), ("Presunto Fatiado", 4, "kg", 24.00),
    ("Bacon", 4, "kg", 32.00), ("Costela Bovina", 4, "kg", 24.50),
    ("Leite Integral 1L", 5, "un", 4.30), ("Queijo Mussarela", 5, "kg", 34.00),
    ("Iogurte Natural 170g", 5, "un", 1.90), ("Manteiga 200g", 5, "un", 10.50),
    ("Requeijão 200g", 5, "un", 6.40), ("Creme de Leite 200g", 5, "un", 2.80),
    ("Detergente 500ml", 6, "un", 1.80), ("Sabão em Pó 1kg", 6, "un", 9.50),
    ("Água Sanitária 1L", 6, "un", 3.20), ("Amaciante 2L", 6, "un", 8.40),
    ("Desinfetante 1L", 6, "un", 4.50), ("Esponja Multiuso", 6, "un", 1.20),
    ("Sabonete 85g", 7, "un", 1.10), ("Shampoo 350ml", 7, "un", 9.80),
    ("Creme Dental 90g", 7, "un", 3.40), ("Papel Higiênico 12 rolos", 7, "un", 14.50),
    ("Desodorante Aerosol", 7, "un", 8.70), ("Absorvente", 7, "un", 4.80),
    ("Pão Francês", 8, "kg", 9.50), ("Bolo de Fubá", 8, "un", 7.20),
    ("Pão de Forma 500g", 8, "un", 6.30), ("Broa de Milho", 8, "un", 3.50),
    ("Rosca Doce", 8, "un", 5.50),
]
# Produtos "isca": margem-alvo baixa e reajuste de preco lento (geram margem negativa).
ISCA = {"Arroz Tipo 1 5kg": .09, "Óleo de Soja 900ml": .10, "Leite Integral 1L": .10,
        "Café Torrado 500g": .12, "Carne Moída": .11, "Cerveja Lata 350ml": .13}
DRIFT_PROD = {"Óleo de Soja 900ml": .022, "Café Torrado 500g": .030, "Carne Moída": .015,
              "Leite Integral 1L": .018, "Arroz Tipo 1 5kg": .012, "Costela Bovina": .014,
              "Queijo Mussarela": .012}
POPULARES = {"Pão Francês", "Leite Integral 1L", "Arroz Tipo 1 5kg", "Feijão Carioca 1kg",
             "Banana Prata", "Refrigerante Cola 2L", "Peito de Frango", "Tomate"}

FORMAS_PGTO = [(1, "Dinheiro"), (2, "Pix"), (3, "Cartão de Débito"),
               (4, "Cartão de Crédito"), (5, "Vale-Alimentação")]
PESO_PGTO = [8, 35, 22, 28, 7]

# id, nome, pct, inicio, fim, [nomes de produtos] ou ("cat", id)
PROMOCOES = [
    (1, "Ofertas de Verão - Bebidas", 12, date(2026, 1, 10), date(2026, 1, 31),
     ["Refrigerante Cola 2L", "Refrigerante Guaraná 2L", "Água de Coco 1L", "Chá Gelado 1,5L", "Cerveja Lata 350ml"]),
    (2, "Semana do Consumidor - Limpeza", 10, date(2026, 3, 9), date(2026, 3, 15), ("cat", 6)),
    (3, "Páscoa Doce", 15, date(2026, 3, 30), date(2026, 4, 5),
     ["Bolo de Fubá", "Rosca Doce", "Broa de Milho"]),
    (4, "Feirão do Café da Manhã", 8, date(2026, 5, 4), date(2026, 5, 17),
     ["Café Torrado 500g", "Leite Integral 1L", "Pão de Forma 500g", "Manteiga 200g", "Açúcar Refinado 1kg"]),
    (5, "Churrasco de Junho", 12, date(2026, 6, 5), date(2026, 6, 14),
     ["Linguiça Toscana", "Costela Bovina", "Cerveja Lata 350ml", "Bacon"]),
    (6, "Festa Junina", 10, date(2026, 6, 15), date(2026, 6, 30),
     ["Farinha de Trigo 1kg", "Açúcar Refinado 1kg", "Biscoito Recheado 130g", "Broa de Milho"]),
    (7, "Aniversário do Mercado - Higiene", 15, date(2026, 8, 17), date(2026, 8, 23), ("cat", 7)),
    (8, "Semana do Hortifruti", 15, date(2026, 9, 7), date(2026, 9, 13),
     ["Maçã", "Laranja", "Banana Prata", "Cenoura"]),
    (9, "Mês das Crianças", 10, date(2026, 10, 5), date(2026, 10, 12),
     ["Biscoito Recheado 130g", "Refrigerante Cola 2L", "Suco de Uva Integral 1L", "Iogurte Natural 170g"]),
]


def preco_psicologico(p):
    """Arredonda para cima terminando em ,x9 (ex.: 6,43 -> 6,49)."""
    return round(math.ceil(p * 10) / 10 - 0.01, 2)


def escreve(nome, cab, linhas):
    with open(os.path.join(SAIDA, nome), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cab)
        w.writerows(linhas)
    print(f"  {nome:24s} {len(linhas):6d} linhas")


def main():
    metas = {c[0]: c[2] / 100 for c in CATEGORIAS}

    # ---- produtos e fornecedores por produto
    produtos = []
    for i, (nome, cat, un, custo) in enumerate(PRODUTOS, start=1):
        forn = random.sample(FORN_CAT[cat], 2)
        fator = {forn[0]: round(random.uniform(.96, .99), 3), forn[1]: round(random.uniform(1.01, 1.06), 3)}
        alvo = ISCA.get(nome, round(metas[cat] + random.uniform(-.03, .03), 3))
        produtos.append(dict(id=i, nome=nome, cat=cat, un=un, custo=custo, forn=forn, fator=fator,
                             alvo=alvo, fase=random.uniform(0, 6.28),
                             drift=DRIFT_PROD.get(nome, DRIFT_CAT[cat])))
    pid = {p["nome"]: p["id"] for p in produtos}

    def custo_em(p, d, forn):
        meses = (d - INI).days / 30.4
        sazon = 1 + 0.12 * math.sin(2 * math.pi * d.timetuple().tm_yday / 365 + p["fase"]) if p["cat"] == 3 else 1
        return round(p["custo"] * (1 + p["drift"]) ** meses * sazon * p["fator"][forn]
                     * (1 + random.gauss(0, .01)), 2)

    # ---- compras (eventos produto x data x fornecedor)
    eventos = []
    for p in produtos:
        passo = 7 if p["cat"] in (3, 4, 5, 8) else 14
        d = INI - timedelta(days=random.randint(1, 7))
        while d <= FIM:
            forn = random.choice(p["forn"])
            qtd = random.randint(10, 40) if p["un"] == "un" else random.randint(7, 28)
            eventos.append((d, forn, p["id"], qtd, custo_em(p, d, forn)))
            d += timedelta(days=passo + random.randint(-2, 2))
    eventos.sort()

    # cabecalhos de compra = (data, fornecedor); ids sequenciais por data
    chaves = sorted({(e[0], e[1]) for e in eventos})
    id_compra = {k: i for i, k in enumerate(chaves, start=1)}
    seq_nf = defaultdict(lambda: 1000)
    compras = []
    for (d, forn), cid in id_compra.items():
        seq_nf[forn] += 1
        compras.append((cid, forn, str(seq_nf[forn]), d.isoformat()))
    itens_compra = []
    for d, forn, prod, qtd, custo in sorted(eventos, key=lambda e: (id_compra[(e[0], e[1])], e[2])):
        itens_compra.append((len(itens_compra) + 1, id_compra[(d, forn)], prod, qtd, custo))

    # linha do tempo de custo por produto: ultima compra <= data
    tl_custo = defaultdict(list)
    for d, forn, prod, qtd, custo in eventos:
        tl_custo[prod].append((d, custo))
    for k in tl_custo:
        tl_custo[k].sort()
    datas_custo = {k: [x[0] for x in v] for k, v in tl_custo.items()}

    def ultimo_custo(prod, d):
        i = bisect_right(datas_custo[prod], d) - 1
        return tl_custo[prod][max(i, 0)][1]

    # ---- historico de preco de venda
    historico, hist_por_prod = [], defaultdict(list)
    for p in produtos:
        if p["nome"] in ISCA:
            passo = 210
        elif p["cat"] == 3:
            passo = 14
        elif p["cat"] == 8:
            passo = 60
        else:
            passo = 75
        datas = [INI]
        d = INI + timedelta(days=random.randint(10, passo))
        while d <= FIM:
            datas.append(d)
            d += timedelta(days=passo + random.randint(-5, 5))
        anterior = None
        for k, d in enumerate(datas):
            preco = preco_psicologico(ultimo_custo(p["id"], d) / (1 - p["alvo"]))
            if preco == anterior:
                continue
            motivo = "Preço inicial" if k == 0 else random.choices(
                ["Reajuste de custo", "Alinhamento com concorrência"], [75, 25])[0]
            hist_por_prod[p["id"]].append([d, preco, motivo])
            anterior = preco
    datas_preco = {k: [x[0] for x in v] for k, v in hist_por_prod.items()}
    hid = 0
    for prod in sorted(hist_por_prod):
        lst = hist_por_prod[prod]
        for k, (d, preco, motivo) in enumerate(lst):
            fim = (lst[k + 1][0] - timedelta(days=1)).isoformat() if k + 1 < len(lst) else ""
            hid += 1
            historico.append((hid, prod, preco, d.isoformat(), fim, motivo))

    def preco_em(prod, d):
        i = bisect_right(datas_preco[prod], d) - 1
        return hist_por_prod[prod][max(i, 0)][1]

    # ---- promocoes
    promo_rows, promo_prod, promo_por_prod = [], [], defaultdict(list)
    for pid_, nome, pct, ini, fim, alvo in PROMOCOES:
        promo_rows.append((pid_, nome, pct, ini.isoformat(), fim.isoformat()))
        if isinstance(alvo, tuple):
            prods = [p["id"] for p in produtos if p["cat"] == alvo[1]]
        else:
            prods = [pid[n] for n in alvo]
        for pr in prods:
            promo_prod.append((pid_, pr))
            promo_por_prod[pr].append((ini, fim, pid_, pct))

    def promo_ativa(prod, d):
        melhor = None
        for ini, fim, pid_, pct in promo_por_prod.get(prod, []):
            if ini <= d <= fim and (melhor is None or pct > melhor[1]):
                melhor = (pid_, pct)
        return melhor

    # ---- vendas
    pesos_base = []
    for p in produtos:
        pesos_base.append(random.lognormvariate(0, .5) * PESO_CAT[p["cat"]]
                          * (2.5 if p["nome"] in POPULARES else 1))
    mult_sem = [.8, .85, .9, .95, 1.25, 1.6, .9]
    horas = list(range(8, 22))
    pesos_hora = [3, 5, 7, 8, 9, 7, 5, 5, 6, 8, 9, 8, 5, 2]
    vendas, itens_venda = [], []
    d = INI
    while d <= FIM:
        n = 13 * mult_sem[d.weekday()] * (1.012 ** ((d - INI).days / 30.4))
        if d.day in (5, 6, 7, 20, 21):
            n *= 1.25
        n = max(3, int(random.gauss(n, 2)))
        pw = [w * (3 if promo_ativa(p["id"], d) else 1) for p, w in zip(produtos, pesos_base)]
        for _ in range(n):
            vid = len(vendas) + 1
            hora = random.choices(horas, pesos_hora)[0]
            dh = datetime(d.year, d.month, d.day, hora, random.randint(0, 59), random.randint(0, 59))
            forma = random.choices([f[0] for f in FORMAS_PGTO], PESO_PGTO)[0]
            vendas.append((vid, forma, dh.strftime("%Y-%m-%d %H:%M:%S")))
            tam = random.choices(range(1, 11), [8, 12, 15, 15, 13, 10, 8, 6, 5, 3])[0]
            escolhidos = set()
            while len(escolhidos) < tam:
                escolhidos.add(random.choices(range(len(produtos)), pw)[0])
            for ix in sorted(escolhidos):
                p = produtos[ix]
                if p["un"] == "kg":
                    qtd = random.choice([.3, .5, .75, 1, 1.2, 1.5, 2, 2.5, 3])
                else:
                    qtd = random.choices([1, 2, 3, 4, 6], [50, 25, 12, 8, 5])[0]
                pa = promo_ativa(p["id"], d)
                if pa and random.random() < .6:
                    qtd = qtd * 1.5 if p["un"] == "kg" else qtd + random.randint(0, 2)
                preco = preco_em(p["id"], d)
                desc = round(preco * pa[1] / 100, 2) if pa else 0.0
                itens_venda.append((len(itens_venda) + 1, vid, p["id"], pa[0] if pa else "",
                                    round(qtd, 3), preco, desc, ultimo_custo(p["id"], d)))
        d += timedelta(days=1)

    # ---- grava CSVs
    print("Gerando CSVs em", os.path.normpath(SAIDA))
    escreve("categoria.csv", ["id_categoria", "nome", "margem_meta_pct"], CATEGORIAS)
    escreve("fornecedor.csv", ["id_fornecedor", "razao_social", "cnpj", "cidade", "uf", "ativo"],
            [(i, r, f"00.000.{i:03d}/0001-00", c, u, "true") for i, r, c, u in FORNECEDORES])
    escreve("produto.csv", ["id_produto", "id_categoria", "sku", "nome", "unidade_medida", "ativo", "data_cadastro"],
            [(p["id"], p["cat"], f"SKU{p['id']:04d}", p["nome"], p["un"], "true", "2025-12-01") for p in produtos])
    escreve("compra.csv", ["id_compra", "id_fornecedor", "numero_nota", "data_compra"], compras)
    escreve("item_compra.csv", ["id_item_compra", "id_compra", "id_produto", "quantidade", "custo_unitario"], itens_compra)
    escreve("historico_preco.csv", ["id_historico_preco", "id_produto", "preco_venda", "data_inicio", "data_fim", "motivo"], historico)
    escreve("promocao.csv", ["id_promocao", "nome", "percentual_desconto", "data_inicio", "data_fim"], promo_rows)
    escreve("promocao_produto.csv", ["id_promocao", "id_produto"], promo_prod)
    escreve("forma_pagamento.csv", ["id_forma_pagamento", "descricao"], FORMAS_PGTO)
    escreve("venda.csv", ["id_venda", "id_forma_pagamento", "data_hora"], vendas)
    escreve("item_venda.csv", ["id_item_venda", "id_venda", "id_produto", "id_promocao", "quantidade",
                               "preco_unitario_tabela", "desconto_unitario", "custo_unitario"], itens_venda)


if __name__ == "__main__":
    main()
