# -*- coding: utf-8 -*-
"""
dashboard/components/charts.py
-------------------------------
Componentes reutilizáveis para geração e exibição de gráficos estatísticos.
"""

from typing import List, Dict, Any
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay

CORES = {"ALTO": "#e74c3c", "MEDIO": "#f39c12", "BAIXO": "#27ae60"}


def plot_risk_distribution(df: pd.DataFrame) -> None:
    """Gráfico de barras da distribuição por nível de risco."""
    contagem = df["nivel_risco"].value_counts()
    fig, ax = plt.subplots(figsize=(5, 3.5))
    ordem = ["ALTO", "MEDIO", "BAIXO"]
    vals = [contagem.get(n, 0) for n in ordem]
    bars = ax.bar(ordem, vals, color=[CORES[n] for n in ordem],
                  edgecolor="white", linewidth=1.5, width=0.5)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                str(v), ha="center", va="bottom", fontweight="bold", color="white")
    ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
    ax.tick_params(colors="white"); ax.spines[:].set_color("#333")
    ax.set_ylabel("Quantidade", color="white")
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def plot_moisture_boxplot(df: pd.DataFrame) -> None:
    """Boxplot de umidade do solo por nível de risco."""
    fig, ax = plt.subplots(figsize=(5, 3.5))
    grupos = [df[df["nivel_risco"] == n]["umidade_solo"].values for n in ["BAIXO", "MEDIO", "ALTO"]]
    bp = ax.boxplot(grupos, labels=["BAIXO", "MEDIO", "ALTO"],
                    patch_artist=True, medianprops={"color": "white", "lw": 2})
    for patch, cor in zip(bp["boxes"], [CORES["BAIXO"], CORES["MEDIO"], CORES["ALTO"]]):
        patch.set_facecolor(cor)
        patch.set_alpha(0.7)
    ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
    ax.tick_params(colors="white"); ax.spines[:].set_color("#333")
    ax.set_ylabel("Umidade do solo (%)", color="white")
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def plot_soil_risk_crosstab(df: pd.DataFrame) -> None:
    """Gráfico empilhado de risco por tipo de solo."""
    pivot = pd.crosstab(df["tipo_solo"], df["nivel_risco"])[["ALTO", "MEDIO", "BAIXO"]]
    fig, ax = plt.subplots(figsize=(5, 3.5))
    pivot.plot(kind="bar", ax=ax, stacked=True,
               color=[CORES["ALTO"], CORES["MEDIO"], CORES["BAIXO"]],
               edgecolor="white", linewidth=0.5)
    ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
    ax.tick_params(colors="white", axis="both"); ax.spines[:].set_color("#333")
    ax.set_ylabel("Qtd registros", color="white"); ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    leg = ax.legend(title="Risco", facecolor="#1e1e2e", labelcolor="white", title_fontsize=9)
    leg.get_title().set_color("white")
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def plot_rain_vs_water_scatter(df: pd.DataFrame) -> None:
    """Scatter plot de Chuva 72h vs Distância da água."""
    fig, ax = plt.subplots(figsize=(5, 3.5))
    for nivel in ["BAIXO", "MEDIO", "ALTO"]:
        sub = df[df["nivel_risco"] == nivel]
        ax.scatter(sub["distancia_agua"], sub["chuva_72h"],
                   c=CORES[nivel], label=nivel, alpha=0.6, s=30)
    ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
    ax.tick_params(colors="white"); ax.spines[:].set_color("#333")
    ax.set_xlabel("Distância da água (m)", color="white")
    ax.set_ylabel("Chuva 72h (mm)", color="white")
    leg = ax.legend(facecolor="#1e1e2e", labelcolor="white")
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def plot_confusion_matrix(y_test, y_pred, labels: List[str], acuracia: float) -> None:
    """Renderiza a matriz de confusão."""
    cm = confusion_matrix(y_test, y_pred)
    fig, ax = plt.subplots(figsize=(5, 4))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels)
    disp.plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set_title(f"Acurácia: {acuracia*100:.1f}%", color="white", pad=12)
    ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white"); ax.yaxis.label.set_color("white")
    ax.spines[:].set_color("#333")
    plt.setp(ax.get_xticklabels(), color="white")
    plt.setp(ax.get_yticklabels(), color="white")
    for text in ax.texts:
        text.set_color("black")
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def plot_feature_importance(modelo, features: List[str]) -> None:
    """Renderiza o gráfico horizontal de importância das variáveis."""
    importancias = pd.Series(modelo.feature_importances_, index=features).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(5, 4))
    cores_imp = [CORES["ALTO"] if v > 0.10 else "#3498db" for v in importancias.values]
    importancias.plot(kind="barh", ax=ax, color=cores_imp)
    ax.axvline(0.10, color="white", linestyle="--", alpha=0.4, lw=1)
    ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
    ax.tick_params(colors="white"); ax.spines[:].set_color("#333")
    ax.set_xlabel("Importância relativa", color="white")
    ax.set_title("Destaque em vermelho: relevância > 10%", color="#aaa", fontsize=9)
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)
