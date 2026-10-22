# -*- coding: utf-8 -*-
"""Desempenho do Random Forest: acurácia, validação cruzada e variáveis mais importantes."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from matplotlib.colors import LinearSegmentedColormap
from sklearn.metrics import ConfusionMatrixDisplay

from dashboard import ui
from dashboard.modelo import avaliar_modelo

ui.configurar_matplotlib()

ui.cabecalho(
    "Desempenho do modelo",
    "Avaliação do Random Forest com 80% dos dados para treino, 20% para teste "
    "e validação cruzada de 5 folds.",
)

try:
    with st.spinner("Avaliando o modelo..."):
        avaliacao = avaliar_modelo()
except FileNotFoundError:
    ui.estado_vazio(
        "model_training",
        "O modelo ainda não foi treinado",
        "Os arquivos do Random Forest não estão na pasta <code>models/</code>. "
        "Treine o modelo uma vez e volte aqui.",
        comando="python python/modelo_ml.py",
    )
    st.stop()

acuracia = avaliacao["acuracia"]
scores_cv = avaliacao["scores_cv"]
labels = avaliacao["labels"]
nomes_labels = [ui.NOMES_RISCO.get(l, l) for l in labels]

m1, m2, m3, m4 = st.columns(4)
m1.metric("Acurácia no teste", f"{acuracia * 100:.1f}%", border=True)
m2.metric("Validação cruzada", f"{scores_cv.mean() * 100:.1f}%", "média de 5 folds",
          delta_color="off", delta_arrow="off", border=True)
m3.metric("Desvio entre folds", f"± {scores_cv.std() * 100:.1f}%", border=True)
m4.metric("Operações de treino", avaliacao["n_treino"], border=True)

col_cm, col_imp = st.columns(2)

with col_cm, ui.cartao("matriz"):
    st.subheader("Matriz de confusão")
    fig, ax = plt.subplots(figsize=(5, 4))
    verdes = LinearSegmentedColormap.from_list("verdes", ["#FFFFFF", "#8FB59C", ui.VERDE_ESCURO])
    ConfusionMatrixDisplay(confusion_matrix=avaliacao["matriz"], display_labels=nomes_labels).plot(
        ax=ax, cmap=verdes, colorbar=False
    )
    ax.grid(False)
    ax.set_xlabel("Previsto")
    ax.set_ylabel("Real")
    st.pyplot(fig, width="stretch")
    plt.close(fig)
    st.caption("A diagonal mostra os acertos. Fora dela, cada célula é um tipo de erro do modelo.")

with col_imp, ui.cartao("importancia"):
    st.subheader("Importância das variáveis")
    importancias = avaliacao["importancias"].sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(5, 4))
    cores = [ui.VERDE if v > 0.10 else "#B9CDBF" for v in importancias.values]
    importancias.plot(kind="barh", ax=ax, color=cores)
    ax.axvline(0.10, color=ui.TEXTO_APOIO, linestyle="--", alpha=0.6, lw=1)
    ax.set_xlabel("Importância relativa")
    st.pyplot(fig, width="stretch")
    plt.close(fig)
    top3 = importancias.sort_values(ascending=False).head(3)
    st.caption(
        "Em verde, as variáveis acima de 10%. As três que mais pesam: "
        + ", ".join(f"**{nome}** ({valor * 100:.1f}%)" for nome, valor in top3.items())
        + "."
    )

with ui.cartao("relatorio"):
    st.subheader("Relatório de classificação")
    relatorio = pd.DataFrame(avaliacao["relatorio"]).T.drop(index=["accuracy"], errors="ignore")
    relatorio = relatorio[["precision", "recall", "f1-score", "support"]]
    relatorio.columns = ["Precisão", "Recall", "F1", "Amostras"]
    relatorio.index = [ui.NOMES_RISCO.get(i, {"macro avg": "Média macro", "weighted avg": "Média ponderada"}.get(i, i))
                       for i in relatorio.index]
    relatorio["Amostras"] = relatorio["Amostras"].astype(int)
    st.dataframe(
        relatorio.style.format({"Precisão": "{:.3f}", "Recall": "{:.3f}", "F1": "{:.3f}"}),
        width="stretch",
    )

with ui.cartao("validacao"):
    st.subheader("Validação cruzada")
    fig, ax = plt.subplots(figsize=(8, 2.6))
    cores_fold = [ui.CORES_RISCO["BAIXO"] if s >= 0.90 else ui.CORES_RISCO["MEDIO"] if s >= 0.80
                  else ui.CORES_RISCO["ALTO"] for s in scores_cv]
    barras = ax.bar([f"Fold {i + 1}" for i in range(len(scores_cv))], scores_cv, color=cores_fold, width=0.5)
    ax.axhline(scores_cv.mean(), color=ui.TEXTO_APOIO, linestyle="--", lw=1.2,
               label=f"Média: {scores_cv.mean() * 100:.1f}%")
    ax.set_ylim(0.7, 1.05)
    for barra, s in zip(barras, scores_cv):
        ax.text(barra.get_x() + barra.get_width() / 2, barra.get_height() + 0.005,
                f"{s * 100:.1f}%", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.set_ylabel("Acurácia")
    ax.legend()
    st.pyplot(fig, width="stretch")
    plt.close(fig)

    c1, c2, c3 = st.columns(3)
    c1.metric("Melhor fold", f"{scores_cv.max() * 100:.1f}%")
    c2.metric("Pior fold", f"{scores_cv.min() * 100:.1f}%")
    c3.metric("Variação", f"{(scores_cv.max() - scores_cv.min()) * 100:.1f} pp")
