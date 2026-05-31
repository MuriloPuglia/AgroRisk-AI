# -*- coding: utf-8 -*-
"""
gerador_dataset.py
------------------
Gera o dataset padronizado para treinamento do modelo de Machine Learning.
Inclui todas as variáveis relevantes para previsão de atolamento em operações agrícolas.

Variável alvo: nivel_risco (BAIXO / MEDIO / ALTO)
"""

import random
import csv
import os

random.seed(42)  # Reprodutibilidade

# ─── Configurações ────────────────────────────────────────────────────────────

TOTAL_REGISTROS   = 300
PROPORCAO_CLASSES = {"BAIXO": 0.33, "MEDIO": 0.34, "ALTO": 0.33}

TIPOS_SOLO  = ["argiloso", "franco", "arenoso"]
TIPOS_PNEU  = ["padrao", "esteira", "alta_flutuacao"]
EQUIPAMENTOS = ["Trator", "Colheitadeira", "Pulverizador"]

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "dataset_agrorisk.csv")

# ─── Funções auxiliares ────────────────────────────────────────────────────────

def ruido(valor, amplitude, minimo, maximo):
    """Adiciona ruído gaussiano para evitar separação perfeita entre classes."""
    perturbado = valor + random.gauss(0, amplitude)
    return round(max(minimo, min(maximo, perturbado)), 1)


def gerar_registro_alto(idx):
    """
    Risco ALTO: combinação crítica de fatores — não obrigatoriamente todos extremos.
    Em campo real, um solo argiloso saturado PERTO da água já é suficiente para ALTO,
    mesmo que a chuva dos últimos 3 dias tenha sido moderada.
    Sobreposição intencional com MEDIO em algumas variáveis isoladas.
    """
    # Fator principal do ALTO: distância crítica ou umidade extrema
    fator_dominante = random.choice(["distancia", "umidade", "combinado"])

    if fator_dominante == "distancia":
        # Perto da água é o fator principal — outros podem ser moderados
        distancia  = random.randint(5, 80)
        umidade    = random.randint(55, 100)     # pode ser médio
        chuva      = random.randint(45, 100)     # pode ser médio
        declividade = random.randint(7, 20)
    elif fator_dominante == "umidade":
        # Solo muito saturado — mesmo longe da água
        umidade    = random.randint(82, 100)
        chuva      = random.randint(70, 100)
        distancia  = random.randint(30, 200)     # não tão perto
        declividade = random.randint(9, 20)
    else:
        # Combinação de múltiplos fatores moderados-altos
        chuva      = random.randint(65, 100)
        umidade    = random.randint(65, 100)
        declividade = random.randint(10, 20)
        distancia  = random.randint(10, 150)

    temperatura = random.randint(24, 33)
    solo        = random.choices(TIPOS_SOLO, weights=[0.70, 0.25, 0.05])[0]
    pneu        = random.choices(TIPOS_PNEU, weights=[0.55, 0.28, 0.17])[0]
    peso        = random.randint(9500, 14918)
    hora        = random.randint(8, 16)
    historico   = random.randint(2, 6)
    equipamento = random.choice(EQUIPAMENTOS)
    ocorrencia  = 1 if random.random() < 0.88 else 0
    return _linha(idx, equipamento, chuva, umidade, declividade, distancia,
                  temperatura, solo, pneu, peso, hora, historico, ocorrencia, "ALTO")


def gerar_registro_medio(idx):
    """
    Risco MÉDIO: zona de transição — propositalmente ambíguo.
    Muitos registros MEDIO se parecem com ALTO ou BAIXO em variáveis individuais.
    É aqui que o modelo vai errar e a acurácia vai cair para ~85-90%.
    """
    # Alguns MEDIOs são "quase ALTO"
    perfil = random.choices(
        ["quase_alto", "quase_baixo", "neutro"],
        weights=[0.30, 0.30, 0.40]
    )[0]

    if perfil == "quase_alto":
        chuva       = random.randint(55, 85)    # overlap com ALTO
        umidade     = random.randint(50, 82)
        declividade = random.randint(8, 14)
        distancia   = random.randint(60, 250)
        solo        = random.choices(TIPOS_SOLO, weights=[0.40, 0.50, 0.10])[0]
    elif perfil == "quase_baixo":
        chuva       = random.randint(20, 55)    # overlap com BAIXO
        umidade     = random.randint(25, 58)
        declividade = random.randint(3, 9)
        distancia   = random.randint(200, 500)
        solo        = random.choices(TIPOS_SOLO, weights=[0.10, 0.50, 0.40])[0]
    else:
        chuva       = random.randint(38, 72)
        umidade     = random.randint(38, 72)
        declividade = random.randint(5, 12)
        distancia   = random.randint(100, 350)
        solo        = random.choices(TIPOS_SOLO, weights=[0.20, 0.55, 0.25])[0]

    temperatura = random.randint(25, 34)
    pneu        = random.choices(TIPOS_PNEU, weights=[0.38, 0.35, 0.27])[0]
    peso        = random.randint(7500, 13000)
    hora        = random.randint(8, 16)
    historico   = random.randint(1, 4)
    equipamento = random.choice(EQUIPAMENTOS)
    ocorrencia  = 1 if random.random() < 0.42 else 0
    return _linha(idx, equipamento, chuva, umidade, declividade, distancia,
                  temperatura, solo, pneu, peso, hora, historico, ocorrencia, "MEDIO")


def gerar_registro_baixo(idx):
    """
    Risco BAIXO: condições seguras — mas com variações realistas.
    Solo seco e longe da água, porém peso e histórico podem ser variados.
    """
    fator = random.choice(["ideal", "moderado"])

    if fator == "ideal":
        chuva       = random.randint(0, 30)
        umidade     = random.randint(0, 35)
        declividade = random.randint(0, 4)
        distancia   = random.randint(400, 1000)
    else:
        # Condições um pouco piores mas ainda BAIXO
        chuva       = random.randint(10, 50)    # leve overlap com MEDIO
        umidade     = random.randint(10, 48)
        declividade = random.randint(1, 7)
        distancia   = random.randint(280, 700)

    temperatura = random.randint(26, 36)
    solo        = random.choices(TIPOS_SOLO, weights=[0.05, 0.22, 0.73])[0]
    pneu        = random.choices(TIPOS_PNEU, weights=[0.18, 0.40, 0.42])[0]
    peso        = random.randint(7025, 11000)
    hora        = random.randint(8, 16)
    historico   = random.randint(0, 3)
    equipamento = random.choice(EQUIPAMENTOS)
    ocorrencia  = 1 if random.random() < 0.06 else 0
    return _linha(idx, equipamento, chuva, umidade, declividade, distancia,
                  temperatura, solo, pneu, peso, hora, historico, ocorrencia, "BAIXO")


def _linha(idx, equipamento, chuva, umidade, declividade, distancia,
           temperatura, solo, pneu, peso, hora, historico, ocorrencia, nivel):
    return {
        "id":                     idx,
        "equipamento":            equipamento,
        "chuva_72h":              round(chuva, 1),
        "umidade_solo":           round(umidade, 1),
        "declividade":            round(declividade, 1),
        "distancia_agua":         round(distancia, 1),
        "temperatura":            round(temperatura, 1),
        "tipo_solo":              solo,
        "tipo_pneu":              pneu,
        "peso_equipamento":       peso,
        "hora_operacao":          hora,
        "historico_atolamentos":  historico,
        "ocorrencia_atolamento":  ocorrencia,
        "nivel_risco":            nivel,
    }


# ─── Geração ───────────────────────────────────────────────────────────────────

def gerar_dataset():
    n_alto  = round(TOTAL_REGISTROS * PROPORCAO_CLASSES["ALTO"])
    n_medio = round(TOTAL_REGISTROS * PROPORCAO_CLASSES["MEDIO"])
    n_baixo = TOTAL_REGISTROS - n_alto - n_medio

    registros = []
    idx = 1

    for _ in range(n_alto):
        registros.append(gerar_registro_alto(idx))
        idx += 1

    for _ in range(n_medio):
        registros.append(gerar_registro_medio(idx))
        idx += 1

    for _ in range(n_baixo):
        registros.append(gerar_registro_baixo(idx))
        idx += 1

    random.shuffle(registros)

    # Reindexar após shuffle
    for i, reg in enumerate(registros, start=1):
        reg["id"] = i

    return registros


# ─── Exportação CSV ────────────────────────────────────────────────────────────

def salvar_csv(registros, caminho):
    colunas = [
        "id", "equipamento", "chuva_72h", "umidade_solo", "declividade",
        "distancia_agua", "temperatura", "tipo_solo", "tipo_pneu",
        "peso_equipamento", "hora_operacao", "historico_atolamentos",
        "ocorrencia_atolamento", "nivel_risco"
    ]
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=colunas)
        writer.writeheader()
        writer.writerows(registros)
    print(f"Dataset salvo em: {caminho}")
    print(f"Total de registros: {len(registros)}")


# ─── Resumo da distribuição ────────────────────────────────────────────────────

def resumo(registros):
    from collections import Counter
    contagem = Counter(r["nivel_risco"] for r in registros)
    print("\n--- Distribuicao por nivel de risco ---")
    for nivel in ["ALTO", "MEDIO", "BAIXO"]:
        n = contagem[nivel]
        print(f"  {nivel:6s}: {n:3d} registros ({n/len(registros)*100:.1f}%)")

    contagem_oc = Counter(r["ocorrencia_atolamento"] for r in registros)
    print("\n--- Distribuicao ocorrencia de atolamento ---")
    print(f"  Atolou     (1): {contagem_oc[1]:3d} registros")
    print(f"  Nao atolou (0): {contagem_oc[0]:3d} registros")


# ─── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Gerando dataset padronizado AgroRisk...")
    dados = gerar_dataset()
    salvar_csv(dados, OUTPUT_PATH)
    resumo(dados)
    print("\nConcluído! Use dataset_agrorisk.csv para treinar o modelo.")
