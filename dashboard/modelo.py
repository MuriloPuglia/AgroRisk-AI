# -*- coding: utf-8 -*-
"""
Modelo Random Forest e dataset usados pelas telas do dashboard.

Carregamento e avaliação ficam em cache: o Streamlit reexecuta a página
a cada interação, e treinar validação cruzada a cada clique é desperdício.
"""

from __future__ import annotations

import os
import pickle

import pandas as pd
import streamlit as st

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(RAIZ, "data", "dataset_agrorisk.csv")
MODEL_PATH = os.path.join(RAIZ, "models", "random_forest_agrorisk.pkl")
ENC_PATH = os.path.join(RAIZ, "models", "label_encoders.pkl")
SCL_PATH = os.path.join(RAIZ, "models", "scaler.pkl")

FEATURES = [
    "chuva_72h", "umidade_solo", "declividade", "distancia_agua",
    "temperatura", "tipo_solo", "tipo_pneu", "peso_equipamento",
    "hora_operacao", "historico_atolamentos", "equipamento",
]


@st.cache_resource
def carregar_modelo():
    with open(MODEL_PATH, "rb") as f:
        modelo = pickle.load(f)
    with open(ENC_PATH, "rb") as f:
        encoders = pickle.load(f)
    with open(SCL_PATH, "rb") as f:
        scaler = pickle.load(f)
    return modelo, encoders, scaler


@st.cache_data
def carregar_dataset() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


def prever_risco(modelo, scaler, encoders, entrada: dict) -> dict:
    le_target = encoders["nivel_risco"]
    row = {
        "chuva_72h":             entrada["chuva_72h"],
        "umidade_solo":          entrada["umidade_solo"],
        "declividade":           entrada["declividade"],
        "distancia_agua":        entrada["distancia_agua"],
        "temperatura":           entrada["temperatura"],
        "tipo_solo":             encoders["tipo_solo"].transform([entrada["tipo_solo"]])[0],
        "tipo_pneu":             encoders["tipo_pneu"].transform([entrada["tipo_pneu"]])[0],
        "peso_equipamento":      entrada["peso_equipamento"],
        "hora_operacao":         entrada["hora_operacao"],
        "historico_atolamentos": entrada["historico_atolamentos"],
        "equipamento":           encoders["equipamento"].transform([entrada["equipamento"]])[0],
    }
    X = scaler.transform([[row[f] for f in FEATURES]])
    classe_enc = modelo.predict(X)[0]
    proba = modelo.predict_proba(X)[0]
    nivel = le_target.inverse_transform([classe_enc])[0]
    probs = {le_target.inverse_transform([i])[0]: round(float(p) * 100, 1)
             for i, p in enumerate(proba)}
    pesos = {"BAIXO": 0, "MEDIO": 50, "ALTO": 100}
    score = round(sum(probs[k] / 100 * pesos[k] for k in probs), 1)
    return {"nivel": nivel, "score": score, "probs": probs}


@st.cache_resource
def avaliar_modelo() -> dict:
    """Divisão 80/20 e validação cruzada de 5 folds, calculadas uma vez."""
    from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
    from sklearn.model_selection import cross_val_score, train_test_split

    modelo, encoders, scaler = carregar_modelo()
    df = carregar_dataset().copy()
    for coluna in ("tipo_solo", "tipo_pneu", "equipamento"):
        df[coluna] = encoders[coluna].transform(df[coluna].astype(str))
    le_tgt = encoders["nivel_risco"]

    X = df[FEATURES]
    y = le_tgt.transform(df["nivel_risco"])
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    X_train_sc = scaler.transform(X_train)
    X_test_sc = scaler.transform(X_test)

    y_pred = modelo.predict(X_test_sc)
    labels = list(le_tgt.classes_)
    return {
        "acuracia": accuracy_score(y_test, y_pred),
        "scores_cv": cross_val_score(modelo, X_train_sc, y_train, cv=5, scoring="accuracy"),
        "n_treino": X_train.shape[0],
        "labels": labels,
        "matriz": confusion_matrix(y_test, y_pred),
        "relatorio": classification_report(y_test, y_pred, target_names=labels, output_dict=True),
        "importancias": pd.Series(modelo.feature_importances_, index=FEATURES),
    }
