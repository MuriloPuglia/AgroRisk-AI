# -*- coding: utf-8 -*-
"""
modelo_ml.py
------------
Modelo preditivo de risco de atolamento em operações agrícolas.
Utiliza Random Forest para classificação em 3 níveis: BAIXO / MEDIO / ALTO

Entradas : variáveis ambientais, de solo e operacionais
Saída    : nivel_risco + score de risco (0-100) + recomendação

Métricas geradas:
  - Matriz de confusão
  - Classification report (precision, recall, F1)
  - Importância das variáveis (feature importance)
  - Curva de acurácia (treino vs. teste)
"""

import os
import pickle
import warnings
import numpy  as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # backend sem janela — salva arquivos direto
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.ensemble         import RandomForestClassifier
from sklearn.model_selection  import train_test_split, cross_val_score
from sklearn.preprocessing    import LabelEncoder, StandardScaler
from sklearn.metrics          import (
    accuracy_score, confusion_matrix,
    classification_report, ConfusionMatrixDisplay
)

warnings.filterwarnings("ignore")

# ─── Caminhos ──────────────────────────────────────────────────────────────────

BASE_DIR     = os.path.dirname(__file__)
DATA_PATH    = os.path.join(BASE_DIR, "..", "data",   "dataset_agrorisk.csv")
MODEL_PATH   = os.path.join(BASE_DIR, "..", "models", "random_forest_agrorisk.pkl")
ENCODER_PATH = os.path.join(BASE_DIR, "..", "models", "label_encoders.pkl")
SCALER_PATH  = os.path.join(BASE_DIR, "..", "models", "scaler.pkl")
PRINTS_DIR   = os.path.join(BASE_DIR, "..", "prints")

os.makedirs(os.path.join(BASE_DIR, "..", "models"), exist_ok=True)
os.makedirs(PRINTS_DIR, exist_ok=True)

# ─── 1. Carregamento dos dados ─────────────────────────────────────────────────

print("=" * 60)
print("  AgroRisk-AI — Modelo Preditivo (Random Forest)")
print("=" * 60)

print("\n[1/6] Carregando dataset...")
df = pd.read_csv(DATA_PATH)
print(f"  Registros carregados : {len(df)}")
print(f"  Colunas              : {list(df.columns)}")

# ─── 2. Análise exploratória rápida ───────────────────────────────────────────

print("\n[2/6] Análise exploratória...")

print("\n  Distribuição da variável alvo (nivel_risco):")
print(df["nivel_risco"].value_counts().to_string(header=False))

print("\n  Estatísticas descritivas:")
print(df.describe(include="all").to_string())

# Verificação de nulos
nulos = df.isnull().sum().sum()
print(f"\n  Valores nulos: {nulos}")

# Verificação de duplicatas
duplicatas = df.duplicated().sum()
print(f"  Registros duplicados: {duplicatas}")

# ─── 3. Pré-processamento ──────────────────────────────────────────────────────

print("\n[3/6] Pré-processamento...")

# Colunas categóricas que precisam de encoding
colunas_categoricas = ["tipo_solo", "tipo_pneu", "equipamento"]

# Guardar encoders para uso no dashboard / predição futura
encoders = {}
df_proc  = df.copy()

for col in colunas_categoricas:
    le = LabelEncoder()
    df_proc[col] = le.fit_transform(df_proc[col].astype(str))
    encoders[col] = le
    print(f"  Encoding '{col}': {list(le.classes_)}")

# Features e target
FEATURES = [
    "chuva_72h", "umidade_solo", "declividade", "distancia_agua",
    "temperatura", "tipo_solo", "tipo_pneu", "peso_equipamento",
    "hora_operacao", "historico_atolamentos", "equipamento"
]
TARGET = "nivel_risco"

X = df_proc[FEATURES]
y = df_proc[TARGET]

# Encoding do target (para métricas)
le_target = LabelEncoder()
y_enc = le_target.fit_transform(y)
encoders["nivel_risco"] = le_target
print(f"\n  Classes do target: {list(le_target.classes_)}")
print(f"  Features utilizadas: {FEATURES}")

# Divisão treino / teste  (80% / 20%)
X_train, X_test, y_train, y_test = train_test_split(
    X, y_enc, test_size=0.2, random_state=42, stratify=y_enc
)
print(f"\n  Treino: {X_train.shape[0]} amostras")
print(f"  Teste : {X_test.shape[0]} amostras")

# Normalização (necessário para features numéricas contínuas)
scaler  = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test  = scaler.transform(X_test)

# ─── 4. Treinamento do Random Forest ──────────────────────────────────────────

print("\n[4/6] Treinando Random Forest...")

modelo = RandomForestClassifier(
    n_estimators=200,      # 200 árvores
    max_depth=10,          # profundidade controlada para evitar overfitting
    min_samples_split=5,
    min_samples_leaf=2,
    class_weight="balanced",  # compensa possível desequilíbrio
    random_state=42,
    n_jobs=-1
)
modelo.fit(X_train, y_train)

# Validação cruzada (5 folds)
scores_cv = cross_val_score(modelo, X_train, y_train, cv=5, scoring="accuracy")
print(f"\n  Validação Cruzada (5-fold):")
print(f"    Acurácia por fold : {[round(s, 4) for s in scores_cv]}")
print(f"    Média             : {scores_cv.mean():.4f}")
print(f"    Desvio padrão     : {scores_cv.std():.4f}")

# ─── 5. Avaliação do modelo ────────────────────────────────────────────────────

print("\n[5/6] Avaliando modelo no conjunto de teste...")

y_pred = modelo.predict(X_test)

acuracia = accuracy_score(y_test, y_pred)
print(f"\n  Acurácia no teste: {acuracia:.4f} ({acuracia*100:.2f}%)")

labels_nome = le_target.classes_

print("\n  Classification Report:")
print(classification_report(y_test, y_pred, target_names=labels_nome))

# ─── 5a. Matriz de confusão ────────────────────────────────────────────────────

print("\n  Gerando matriz de confusão...")

cm = confusion_matrix(y_test, y_pred)

fig, ax = plt.subplots(figsize=(7, 5))
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels_nome)
disp.plot(ax=ax, cmap="Blues", colorbar=False)
ax.set_title(
    f"Matriz de Confusão — Random Forest\nAcurácia: {acuracia*100:.1f}%",
    fontsize=13, pad=12
)
plt.tight_layout()
caminho_cm = os.path.join(PRINTS_DIR, "matriz_confusao.png")
plt.savefig(caminho_cm, dpi=150)
plt.close()
print(f"  Salvo em: {caminho_cm}")

# ─── 5b. Importância das variáveis ────────────────────────────────────────────

print("\n  Gerando gráfico de importância das variáveis...")

importancias = pd.Series(modelo.feature_importances_, index=FEATURES)
importancias = importancias.sort_values(ascending=True)

fig, ax = plt.subplots(figsize=(8, 6))
cores = ["#e74c3c" if v > 0.10 else "#3498db" for v in importancias.values]
importancias.plot(kind="barh", ax=ax, color=cores)
ax.set_title("Importância das Variáveis — Random Forest", fontsize=13)
ax.set_xlabel("Importância relativa")
ax.axvline(0.10, color="red", linestyle="--", alpha=0.5, label="Limiar 10%")
ax.legend()
plt.tight_layout()
caminho_imp = os.path.join(PRINTS_DIR, "importancia_variaveis.png")
plt.savefig(caminho_imp, dpi=150)
plt.close()
print(f"  Salvo em: {caminho_imp}")

# ─── 5c. Correlação entre variáveis numéricas ──────────────────────────────────

print("\n  Gerando mapa de correlação...")

colunas_num = [
    "chuva_72h", "umidade_solo", "declividade", "distancia_agua",
    "temperatura", "peso_equipamento", "hora_operacao", "historico_atolamentos",
    "ocorrencia_atolamento"
]
corr = df[colunas_num].corr()

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(
    corr, annot=True, fmt=".2f", cmap="RdYlGn",
    center=0, square=True, linewidths=0.5, ax=ax
)
ax.set_title("Mapa de Correlação — Variáveis Numéricas", fontsize=13)
plt.tight_layout()
caminho_corr = os.path.join(PRINTS_DIR, "mapa_correlacao.png")
plt.savefig(caminho_corr, dpi=150)
plt.close()
print(f"  Salvo em: {caminho_corr}")

# ─── 5d. Distribuição do risco por tipo de solo ───────────────────────────────

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Distribuição geral
ordem = ["ALTO", "MEDIO", "BAIXO"]
cores_risco = {"ALTO": "#e74c3c", "MEDIO": "#f39c12", "BAIXO": "#2ecc71"}
contagem = df["nivel_risco"].value_counts().reindex(ordem)
contagem.plot(kind="bar", ax=axes[0],
              color=[cores_risco[n] for n in ordem], edgecolor="white")
axes[0].set_title("Distribuição Geral do Risco", fontsize=12)
axes[0].set_xlabel("Nível de Risco")
axes[0].set_ylabel("Quantidade")
axes[0].tick_params(axis="x", rotation=0)

# Risco por tipo de solo
df_pivot = pd.crosstab(df["tipo_solo"], df["nivel_risco"])[ordem]
df_pivot.plot(kind="bar", ax=axes[1],
              color=[cores_risco[n] for n in ordem], edgecolor="white")
axes[1].set_title("Risco por Tipo de Solo", fontsize=12)
axes[1].set_xlabel("Tipo de Solo")
axes[1].set_ylabel("Quantidade")
axes[1].tick_params(axis="x", rotation=0)
axes[1].legend(title="Nível de Risco")

plt.tight_layout()
caminho_dist = os.path.join(PRINTS_DIR, "distribuicao_risco.png")
plt.savefig(caminho_dist, dpi=150)
plt.close()
print(f"  Salvo em: {caminho_dist}")

# ─── 6. Salvamento do modelo ───────────────────────────────────────────────────

print("\n[6/6] Salvando modelo, encoders e scaler...")

with open(MODEL_PATH,   "wb") as f:
    pickle.dump(modelo,   f)

with open(ENCODER_PATH, "wb") as f:
    pickle.dump(encoders, f)

with open(SCALER_PATH,  "wb") as f:
    pickle.dump(scaler,   f)

print(f"  Modelo  salvo em: {MODEL_PATH}")
print(f"  Encoders salvos em: {ENCODER_PATH}")
print(f"  Scaler  salvo em: {SCALER_PATH}")

# ─── Função de predição reutilizável (usada também pelo dashboard) ─────────────

def calcular_score_risco(modelo, scaler, encoders, entrada: dict) -> dict:
    """
    Recebe um dicionário com os dados da operação e retorna:
      - nivel_risco  : BAIXO / MEDIO / ALTO
      - score        : 0 a 100
      - recomendacao : texto orientativo para o operador
      - probabilidades: dict com prob de cada classe
    """
    FEATURES_PRED = [
        "chuva_72h", "umidade_solo", "declividade", "distancia_agua",
        "temperatura", "tipo_solo", "tipo_pneu", "peso_equipamento",
        "hora_operacao", "historico_atolamentos", "equipamento"
    ]

    le_target  = encoders["nivel_risco"]
    le_solo    = encoders["tipo_solo"]
    le_pneu    = encoders["tipo_pneu"]
    le_equip   = encoders["equipamento"]

    row = {
        "chuva_72h":              entrada["chuva_72h"],
        "umidade_solo":           entrada["umidade_solo"],
        "declividade":            entrada["declividade"],
        "distancia_agua":         entrada["distancia_agua"],
        "temperatura":            entrada["temperatura"],
        "tipo_solo":              le_solo.transform([entrada["tipo_solo"]])[0],
        "tipo_pneu":              le_pneu.transform([entrada["tipo_pneu"]])[0],
        "peso_equipamento":       entrada["peso_equipamento"],
        "hora_operacao":          entrada["hora_operacao"],
        "historico_atolamentos":  entrada["historico_atolamentos"],
        "equipamento":            le_equip.transform([entrada["equipamento"]])[0],
    }

    X_pred = scaler.transform([list(row[f] for f in FEATURES_PRED)])

    classe_enc = modelo.predict(X_pred)[0]
    proba      = modelo.predict_proba(X_pred)[0]

    nivel  = le_target.inverse_transform([classe_enc])[0]
    probs  = {le_target.inverse_transform([i])[0]: round(float(p) * 100, 1)
              for i, p in enumerate(proba)}

    # Score 0-100: ponderação das probabilidades por peso de risco
    pesos = {"BAIXO": 0, "MEDIO": 50, "ALTO": 100}
    score = sum(probs[k] / 100 * pesos[k] for k in probs)
    score = round(score, 1)

    # Recomendações por nível
    recomendacoes = {
        "ALTO": (
            "[RISCO ALTO] Operacao nao recomendada. "
            "Solo saturado e/ou proximidade critica de corpos d'agua detectada. "
            "Suspenda as atividades ate melhora das condicoes climaticas."
        ),
        "MEDIO": (
            "[RISCO MEDIO] Prossiga com cautela. "
            "Monitore umidade do solo e reduza velocidade em areas inclinadas. "
            "Prefira pneus de esteira ou alta flutuacao."
        ),
        "BAIXO": (
            "[RISCO BAIXO] Condicoes favoraveis para operacao. "
            "Mantenha monitoramento padrao e verifique historico da area."
        ),
    }

    return {
        "nivel_risco":   nivel,
        "score":         score,
        "probabilidades": probs,
        "recomendacao":  recomendacoes[nivel],
    }


# ─── Teste rápido da função de predição ───────────────────────────────────────

print("\n--- Teste de predicao ---")
exemplo_alto = {
    "chuva_72h": 92, "umidade_solo": 88, "declividade": 15,
    "distancia_agua": 45, "temperatura": 27, "tipo_solo": "argiloso",
    "tipo_pneu": "padrao", "peso_equipamento": 13000,
    "hora_operacao": 10, "historico_atolamentos": 4,
    "equipamento": "Trator"
}
resultado = calcular_score_risco(modelo, scaler, encoders, exemplo_alto)
print(f"  Entrada  : {exemplo_alto}")
print(f"  Nível    : {resultado['nivel_risco']}")
print(f"  Score    : {resultado['score']}/100")
print(f"  Probs    : {resultado['probabilidades']}")
print(f"  Rec.     : {resultado['recomendacao']}")

print("\n" + "=" * 60)
print("  Treinamento concluído com sucesso!")
print("  Arquivos gerados em /prints e /models")
print("=" * 60)
