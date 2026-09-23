# python/modelo_ml.py

import os
import warnings

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.pipeline import Pipeline


warnings.filterwarnings("ignore")


# ============================================================
# DIRETÓRIOS
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "models")
PRINT_DIR = os.path.join(BASE_DIR, "prints")

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(PRINT_DIR, exist_ok=True)


# ============================================================
# DATASETS
# ============================================================

DATASET_VALIDADO = os.path.join(
    DATA_DIR,
    "dataset_agrorisk_validado.csv"
)

DATASET_ORIGINAL = os.path.join(
    DATA_DIR,
    "dataset_agrorisk.csv"
)


# ============================================================
# FEATURES
# ============================================================

FEATURES_NUMERICAS = [
    "chuva_72h",
    "umidade_solo",
    "declividade",
    "distancia_agua",
    "temperatura",
    "peso_equipamento",
    "hora_operacao",
    "historico_atolamentos",
]

FEATURES_CATEGORICAS = [
    "equipamento",
    "tipo_solo",
    "tipo_pneu",
]

FEATURES = FEATURES_NUMERICAS + FEATURES_CATEGORICAS

TARGET = "nivel_risco"


# ============================================================
# SCORER DO GRIDSEARCH
# ============================================================

def f1_alto_scorer(estimator, X, y):
    """
    Calcula o F1-score exclusivamente da classe ALTO.

    O LabelEncoder utilizado no treinamento transforma:
        ALTO  -> 0
        BAIXO -> 1
        MEDIO -> 2

    Como ALTO é a classe crítica, o GridSearchCV deve
    selecionar o modelo que maximiza especificamente
    o F1 dessa classe.
    """

    y_pred = estimator.predict(X)

    # ALTO = classe 0
    y_alto_real = (y == 0)
    y_alto_pred = (y_pred == 0)

    return f1_score(
        y_alto_real,
        y_alto_pred,
        zero_division=0
    )


# ============================================================
# CARREGAR DATASET
# ============================================================

def carregar_dataset():

    if os.path.exists(DATASET_VALIDADO):

        caminho = DATASET_VALIDADO

        print(
            f"Dataset utilizado: {caminho}"
        )

    elif os.path.exists(DATASET_ORIGINAL):

        caminho = DATASET_ORIGINAL

        print(
            "Dataset validado não encontrado. "
            "Utilizando dataset original."
        )

    else:

        raise FileNotFoundError(
            "Nenhum dataset encontrado."
        )

    df = pd.read_csv(caminho)

    print(
        f"Registros carregados: {len(df)}"
    )

    return df


# ============================================================
# PREPARAÇÃO DOS DADOS
# ============================================================

def preparar_dados(df):

    colunas_necessarias = FEATURES + [TARGET]

    faltantes = [
        coluna
        for coluna in colunas_necessarias
        if coluna not in df.columns
    ]

    if faltantes:

        raise ValueError(
            f"Colunas obrigatórias ausentes: {faltantes}"
        )

    df = df.copy()

    X = df[FEATURES].copy()

    y = (
        df[TARGET]
        .astype(str)
        .str.upper()
    )

    # --------------------------------------------------------
    # NUMÉRICAS
    # --------------------------------------------------------

    for coluna in FEATURES_NUMERICAS:

        X[coluna] = pd.to_numeric(
            X[coluna],
            errors="coerce"
        )

    # --------------------------------------------------------
    # IMPUTAÇÃO NUMÉRICA
    # --------------------------------------------------------

    for coluna in FEATURES_NUMERICAS:

        if X[coluna].isna().any():

            mediana = X[coluna].median()

            if pd.isna(mediana):
                mediana = 0

            X[coluna] = X[coluna].fillna(
                mediana
            )

    # --------------------------------------------------------
    # CATEGÓRICAS
    # --------------------------------------------------------

    for coluna in FEATURES_CATEGORICAS:

        X[coluna] = (
            X[coluna]
            .fillna("desconhecido")
            .astype(str)
        )

    # --------------------------------------------------------
    # ENCODERS
    # --------------------------------------------------------

    encoders = {}

    for coluna in FEATURES_CATEGORICAS:

        encoder = LabelEncoder()

        X[coluna] = encoder.fit_transform(
            X[coluna].astype(str)
        )

        encoders[coluna] = encoder

    # --------------------------------------------------------
    # TARGET
    # --------------------------------------------------------

    target_encoder = LabelEncoder()

    y_encoded = target_encoder.fit_transform(y)

    print("\nClasses encontradas:")

    for classe, codigo in zip(
        target_encoder.classes_,
        range(len(target_encoder.classes_))
    ):

        print(
            f"  {classe}: {codigo}"
        )

    return (
        X,
        y_encoded,
        encoders,
        target_encoder
    )


# ============================================================
# ANÁLISE DE ERROS
# ============================================================

def gerar_analise_erros(
    df_teste,
    y_true,
    y_pred,
    target_encoder,
    X_teste,
    importancias
):

    nomes_classes = target_encoder.classes_

    y_true_nome = target_encoder.inverse_transform(
        y_true
    )

    y_pred_nome = target_encoder.inverse_transform(
        y_pred
    )

    resultado = df_teste.copy()

    resultado["real"] = y_true_nome
    resultado["previsto"] = y_pred_nome

    # --------------------------------------------------------
    # FALSOS BAIXO
    # --------------------------------------------------------

    falsos_baixos = resultado[
        (resultado["real"] == "ALTO") &
        (resultado["previsto"] == "BAIXO")
    ].copy()

    # --------------------------------------------------------
    # FALSOS ALTO
    # --------------------------------------------------------

    falsos_altos = resultado[
        (resultado["real"] != "ALTO") &
        (resultado["previsto"] == "ALTO")
    ].copy()

    # --------------------------------------------------------
    # SALVAR CASOS
    # --------------------------------------------------------

    caminho_fb = os.path.join(
        PRINT_DIR,
        "falsos_baixos.csv"
    )

    caminho_fa = os.path.join(
        PRINT_DIR,
        "falsos_altos.csv"
    )

    falsos_baixos.to_csv(
        caminho_fb,
        index=False,
        encoding="utf-8-sig"
    )

    falsos_altos.to_csv(
        caminho_fa,
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # TOP FEATURES
    # --------------------------------------------------------

    top_features = (
        importancias
        .sort_values(
            "importancia",
            ascending=False
        )
        .head(5)
    )

    linhas = []

    linhas.append(
        "# Análise de Erros do Modelo\n"
    )

    # --------------------------------------------------------
    # FALSOS BAIXO
    # --------------------------------------------------------

    linhas.append(
        "## 1. Falsos BAIXO\n"
    )

    linhas.append(
        f"Quantidade encontrada: **{len(falsos_baixos)}**.\n"
    )

    if len(falsos_baixos) > 0:

        linhas.append(
            "Esses casos representam operações classificadas "
            "como BAIXO pelo modelo, mas cujo risco real era ALTO.\n"
        )

        linhas.append(
            "Casos encontrados:\n"
        )

        colunas_exibir = [
            coluna
            for coluna in [
                "id",
                "equipamento",
                "tipo_solo",
                "tipo_pneu",
                "chuva_72h",
                "umidade_solo",
                "declividade",
                "distancia_agua",
                "temperatura",
                "peso_equipamento",
                "historico_atolamentos"
            ]
            if coluna in falsos_baixos.columns
        ]

        linhas.append(
            falsos_baixos[
                colunas_exibir
            ].to_string(index=False)
        )

        linhas.append("\n")

    else:

        linhas.append(
            "Nenhum falso BAIXO foi encontrado no conjunto "
            "de teste. Portanto, não existem casos individuais "
            "para detalhamento nesta execução.\n"
        )

    # --------------------------------------------------------
    # FALSOS ALTO
    # --------------------------------------------------------

    linhas.append(
        "## 2. Falsos ALTO\n"
    )

    linhas.append(
        f"Quantidade encontrada: **{len(falsos_altos)}**.\n"
    )

    if len(falsos_altos) > 0:

        linhas.append(
            "Esses casos representam operações classificadas "
            "como ALTO pelo modelo, mas cujo risco real era "
            "MEDIO ou BAIXO.\n"
        )

        linhas.append(
            "Casos encontrados:\n"
        )

        colunas_exibir = [
            coluna
            for coluna in [
                "id",
                "equipamento",
                "tipo_solo",
                "tipo_pneu",
                "chuva_72h",
                "umidade_solo",
                "declividade",
                "distancia_agua",
                "temperatura",
                "peso_equipamento",
                "historico_atolamentos"
            ]
            if coluna in falsos_altos.columns
        ]

        linhas.append(
            falsos_altos[
                colunas_exibir
            ].to_string(index=False)
        )

        linhas.append("\n")

    else:

        linhas.append(
            "Nenhum falso ALTO foi encontrado no conjunto "
            "de teste. Portanto, não existem casos individuais "
            "para detalhamento nesta execução.\n"
        )

    # --------------------------------------------------------
    # FEATURES
    # --------------------------------------------------------

    linhas.append(
        "## 3. Variáveis mais relevantes para o modelo\n"
    )

    linhas.append(
        "A importância das features abaixo representa a "
        "contribuição relativa utilizada pelo Random Forest "
        "para as decisões do modelo. Não deve ser interpretada "
        "como causalidade.\n"
    )

    for _, linha in top_features.iterrows():

        linhas.append(
            f"- **{linha['feature']}**: "
            f"{linha['importancia']:.4f}\n"
        )

    # --------------------------------------------------------
    # AÇÕES
    # --------------------------------------------------------

    linhas.append(
        "\n## 4. Ações recomendadas para redução de erros\n"
    )

    linhas.append(
        "1. Avaliar a calibração das probabilidades do modelo "
        "com dados reais de campo antes de alterar o limiar "
        "de alerta crítico.\n"
    )

    linhas.append(
        "2. Monitorar especialmente as variáveis de maior "
        "importância, principalmente distância da água, "
        "umidade do solo, declividade e chuva acumulada.\n"
    )

    linhas.append(
        "3. Considerar novas features relacionadas ao contexto "
        "da operação, como histórico temporal mais detalhado, "
        "condição meteorológica no momento da operação e "
        "características adicionais do terreno.\n"
    )

    linhas.append(
        "4. Reavaliar o modelo periodicamente conforme novos "
        "dados reais sejam incorporados ao conjunto de treinamento.\n"
    )

    linhas.append(
        "5. Caso dados reais revelem falsos BAIXO recorrentes, "
        "testar pós-processamento com limiar de probabilidade "
        "mais conservador para a classe ALTO.\n"
    )

    caminho_relatorio = os.path.join(
        PRINT_DIR,
        "analise_erros.md"
    )

    with open(
        caminho_relatorio,
        "w",
        encoding="utf-8"
    ) as arquivo:

        arquivo.write(
            "\n".join(linhas)
        )

    print(
        f"\nAnálise de erros salva em: "
        f"{caminho_relatorio}"
    )

    print(
        f"Falsos BAIXO: {len(falsos_baixos)}"
    )

    print(
        f"Falsos ALTO: {len(falsos_altos)}"
    )

    return (
        falsos_baixos,
        falsos_altos
    )


# ============================================================
# TREINAMENTO
# ============================================================

def treinar_modelo():

    print("\n" + "=" * 70)
    print("TREINAMENTO DO MODELO RANDOM FOREST")
    print("=" * 70)

    df = carregar_dataset()

    (
        X,
        y,
        encoders,
        target_encoder
    ) = preparar_dados(df)

    print(
        f"\nQuantidade de features utilizadas: "
        f"{len(FEATURES)}"
    )

    print(
        f"Features: {FEATURES}"
    )

    # --------------------------------------------------------
    # TRAIN / TEST
    # --------------------------------------------------------

    (
        X_train,
        X_test,
        y_train,
        y_test,
        df_train,
        df_test
    ) = train_test_split(
        X,
        y,
        df,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print(
        f"\nTreino: {len(X_train)} registros"
    )

    print(
        f"Teste: {len(X_test)} registros"
    )

    # --------------------------------------------------------
    # PIPELINE
    # --------------------------------------------------------

    pipeline = Pipeline(
        steps=[
            (
                "scaler",
                StandardScaler()
            ),
            (
                "modelo",
                RandomForestClassifier(
                    random_state=42,
                    n_jobs=-1
                )
            )
        ]
    )

    # --------------------------------------------------------
    # GRIDSEARCH
    # --------------------------------------------------------

    param_grid = {

        "modelo__n_estimators": [
            100,
            200,
            300
        ],

        "modelo__max_depth": [
            5,
            10,
            15,
            None
        ],

        "modelo__min_samples_split": [
            2,
            5,
            10
        ],

        "modelo__min_samples_leaf": [
            1,
            2,
            4
        ],

        "modelo__class_weight": [
            "balanced",
            "balanced_subsample",
            None
        ]
    }

    total_combinacoes = (
        3 * 4 * 3 * 3 * 3
    )

    print(
        f"\nGridSearchCV:"
        f" {total_combinacoes} combinações"
        f" × 5 folds"
    )

    grid = GridSearchCV(
        estimator=pipeline,
        param_grid=param_grid,
        scoring=f1_alto_scorer,
        cv=5,
        n_jobs=-1,
        verbose=1,
        refit=True
    )

    grid.fit(
        X_train,
        y_train
    )

    modelo_final = grid.best_estimator_

    print(
        "\nMelhores hiperparâmetros:"
    )

    print(
        grid.best_params_
    )

    print(
        f"\nMelhor F1-ALTO no CV: "
        f"{grid.best_score_:.4f}"
    )

    # --------------------------------------------------------
    # MELHORES PARÂMETROS
    # --------------------------------------------------------

    melhores_params = pd.DataFrame(
        [
            {
                "parametro": chave,
                "valor": valor
            }
            for chave, valor in grid.best_params_.items()
        ]
    )

    melhores_params.loc[
        len(melhores_params)
    ] = [
        "f1_alto_cv",
        grid.best_score_
    ]

    melhores_params.to_csv(
        os.path.join(
            PRINT_DIR,
            "melhores_hiperparametros.csv"
        ),
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # PREDIÇÃO
    # --------------------------------------------------------

    y_pred = modelo_final.predict(
        X_test
    )

    y_proba = modelo_final.predict_proba(
        X_test
    )

    # --------------------------------------------------------
    # MÉTRICAS
    # --------------------------------------------------------

    accuracy = accuracy_score(
        y_test,
        y_pred
    )

    mcc = matthews_corrcoef(
        y_test,
        y_pred
    )

    nomes_classes = target_encoder.classes_

    relatorio = classification_report(
        y_test,
        y_pred,
        target_names=nomes_classes,
        output_dict=True,
        zero_division=0
    )

    # --------------------------------------------------------
    # MÉTRICAS ALTO
    # --------------------------------------------------------

    if "ALTO" in nomes_classes:

        indice_alto = list(
            nomes_classes
        ).index("ALTO")

        recall_alto = recall_score(
            y_test,
            y_pred,
            labels=[indice_alto],
            average="macro",
            zero_division=0
        )

        f1_alto = f1_score(
            y_test,
            y_pred,
            labels=[indice_alto],
            average="macro",
            zero_division=0
        )

        precision_alto = precision_score(
            y_test,
            y_pred,
            labels=[indice_alto],
            average="macro",
            zero_division=0
        )

    else:

        recall_alto = 0
        f1_alto = 0
        precision_alto = 0

    print("\n" + "=" * 70)
    print("MÉTRICAS")
    print("=" * 70)

    print(
        f"Acurácia: {accuracy:.4f}"
    )

    print(
        f"Precision ALTO: {precision_alto:.4f}"
    )

    print(
        f"Recall ALTO: {recall_alto:.4f}"
    )

    print(
        f"F1 ALTO: {f1_alto:.4f}"
    )

    print(
        f"MCC: {mcc:.4f}"
    )

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            y_pred,
            target_names=nomes_classes,
            zero_division=0
        )
    )

    # --------------------------------------------------------
    # SALVAR MÉTRICAS
    # --------------------------------------------------------

    linhas_metricas = []

    for classe in nomes_classes:

        linhas_metricas.append(
            {
                "metrica": "precision",
                "classe": classe,
                "valor": relatorio[classe]["precision"]
            }
        )

        linhas_metricas.append(
            {
                "metrica": "recall",
                "classe": classe,
                "valor": relatorio[classe]["recall"]
            }
        )

        linhas_metricas.append(
            {
                "metrica": "f1",
                "classe": classe,
                "valor": relatorio[classe]["f1-score"]
            }
        )

    linhas_metricas.extend(
        [
            {
                "metrica": "accuracy",
                "classe": "GERAL",
                "valor": accuracy
            },
            {
                "metrica": "mcc",
                "classe": "GERAL",
                "valor": mcc
            },
            {
                "metrica": "recall",
                "classe": "ALTO",
                "valor": recall_alto
            },
            {
                "metrica": "f1",
                "classe": "ALTO",
                "valor": f1_alto
            },
            {
                "metrica": "f1_cv",
                "classe": "ALTO",
                "valor": grid.best_score_
            }
        ]
    )

    metricas_df = pd.DataFrame(
        linhas_metricas
    )

    metricas_df.to_csv(
        os.path.join(
            PRINT_DIR,
            "metricas_modelo.csv"
        ),
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # MATRIZ DE CONFUSÃO
    # --------------------------------------------------------

    cm = confusion_matrix(
        y_test,
        y_pred
    )

    plt.figure(
        figsize=(7, 6)
    )

    plt.imshow(cm)

    plt.title(
        "Matriz de Confusão - Random Forest"
    )

    plt.xlabel(
        "Classe Predita"
    )

    plt.ylabel(
        "Classe Real"
    )

    plt.xticks(
        range(len(nomes_classes)),
        nomes_classes
    )

    plt.yticks(
        range(len(nomes_classes)),
        nomes_classes
    )

    for i in range(
        len(nomes_classes)
    ):

        for j in range(
            len(nomes_classes)
        ):

            plt.text(
                j,
                i,
                cm[i, j],
                ha="center",
                va="center"
            )

    plt.tight_layout()

    plt.savefig(
        os.path.join(
            PRINT_DIR,
            "matriz_confusao.png"
        ),
        dpi=150
    )

    plt.close()

    # --------------------------------------------------------
    # ROC AUC
    # --------------------------------------------------------

    y_test_bin = np.zeros(
        (
            len(y_test),
            len(nomes_classes)
        )
    )

    for i, classe in enumerate(y_test):

        y_test_bin[i, classe] = 1

    auc_geral = roc_auc_score(
        y_test_bin,
        y_proba,
        multi_class="ovr",
        average="macro"
    )

    roc_metricas = []

    plt.figure(
        figsize=(8, 6)
    )

    for i, classe in enumerate(
        nomes_classes
    ):

        if len(
            np.unique(y_test_bin[:, i])
        ) < 2:

            continue

        fpr, tpr, _ = roc_curve(
            y_test_bin[:, i],
            y_proba[:, i]
        )

        auc_classe = roc_auc_score(
            y_test_bin[:, i],
            y_proba[:, i]
        )

        roc_metricas.append(
            {
                "classe": classe,
                "auc": auc_classe
            }
        )

        plt.plot(
            fpr,
            tpr,
            label=f"{classe} AUC={auc_classe:.4f}"
        )

    plt.plot(
        [0, 1],
        [0, 1],
        linestyle="--"
    )

    plt.xlabel(
        "False Positive Rate"
    )

    plt.ylabel(
        "True Positive Rate"
    )

    plt.title(
        "ROC AUC - One-vs-Rest"
    )

    plt.legend()

    plt.tight_layout()

    plt.savefig(
        os.path.join(
            PRINT_DIR,
            "roc_auc.png"
        ),
        dpi=150
    )

    plt.close()

    roc_metricas.append(
        {
            "classe": "MACRO_OVR",
            "auc": auc_geral
        }
    )

    pd.DataFrame(
        roc_metricas
    ).to_csv(
        os.path.join(
            PRINT_DIR,
            "roc_auc_metricas.csv"
        ),
        index=False,
        encoding="utf-8-sig"
    )

    print(
        f"\nROC AUC macro OVR: "
        f"{auc_geral:.4f}"
    )

    # --------------------------------------------------------
    # IMPORTÂNCIA DAS FEATURES
    # --------------------------------------------------------

    modelo_rf = modelo_final.named_steps[
        "modelo"
    ]

    importancias = pd.DataFrame(
        {
            "feature": FEATURES,
            "importancia": (
                modelo_rf.feature_importances_
            )
        }
    ).sort_values(
        "importancia",
        ascending=False
    )

    importancias.to_csv(
        os.path.join(
            PRINT_DIR,
            "feature_importance.csv"
        ),
        index=False,
        encoding="utf-8-sig"
    )

    print("\nImportância das features:")

    print(
        importancias.to_string(
            index=False
        )
    )

    # --------------------------------------------------------
    # ANÁLISE DE ERROS
    # --------------------------------------------------------

    gerar_analise_erros(
        df_teste=df_test,
        y_true=y_test,
        y_pred=y_pred,
        target_encoder=target_encoder,
        X_teste=X_test,
        importancias=importancias
    )

    # --------------------------------------------------------
    # SALVAR MODELO
    # --------------------------------------------------------

    caminho_modelo = os.path.join(
        MODEL_DIR,
        "modelo_random_forest.pkl"
    )

    joblib.dump(
        modelo_final,
        caminho_modelo
    )

    joblib.dump(
        encoders,
        os.path.join(
            MODEL_DIR,
            "encoders.pkl"
        )
    )

    joblib.dump(
        target_encoder,
        os.path.join(
            MODEL_DIR,
            "target_encoder.pkl"
        )
    )

    scaler = modelo_final.named_steps[
        "scaler"
    ]

    joblib.dump(
        scaler,
        os.path.join(
            MODEL_DIR,
            "scaler.pkl"
        )
    )

    print(
        f"\nModelo salvo em: "
        f"{caminho_modelo}"
    )

    return {
        "modelo": modelo_final,
        "encoders": encoders,
        "target_encoder": target_encoder,
        "accuracy": accuracy,
        "recall_alto": recall_alto,
        "f1_alto": f1_alto,
        "mcc": mcc,
        "roc_auc": auc_geral
    }


# ============================================================
# INFERÊNCIA
# ============================================================

def calcular_score_risco(
    modelo,
    encoders,
    target_encoder,
    dados
):

    dados = dados.copy()

    # --------------------------------------------------------
    # CATEGÓRICAS
    # --------------------------------------------------------

    for coluna in FEATURES_CATEGORICAS:

        encoder = encoders[coluna]

        valor = str(
            dados[coluna]
        )

        if valor not in encoder.classes_:

            raise ValueError(
                f"Valor desconhecido para "
                f"{coluna}: {valor}"
            )

        dados[coluna] = encoder.transform(
            [valor]
        )[0]

    # --------------------------------------------------------
    # NUMÉRICAS
    # --------------------------------------------------------

    for coluna in FEATURES_NUMERICAS:

        dados[coluna] = pd.to_numeric(
            dados[coluna],
            errors="coerce"
        )

    X = pd.DataFrame(
        [dados[FEATURES].values],
        columns=FEATURES
    )

    probabilidades = modelo.predict_proba(
        X
    )[0]

    classes_modelo = (
        target_encoder.classes_
    )

    probabilidades_por_classe = {
        classe: prob
        for classe, prob
        in zip(
            classes_modelo,
            probabilidades
        )
    }

    prob_alto = probabilidades_por_classe.get(
        "ALTO",
        0
    )

    prob_medio = probabilidades_por_classe.get(
        "MEDIO",
        0
    )

    prob_baixo = probabilidades_por_classe.get(
        "BAIXO",
        0
    )

    # --------------------------------------------------------
    # LIMIAR CRÍTICO
    # --------------------------------------------------------

    if prob_alto >= 0.60:

        nivel_risco = "ALTO"

    else:

        classe_predita = classes_modelo[
            np.argmax(probabilidades)
        ]

        nivel_risco = classe_predita

    # --------------------------------------------------------
    # SCORE
    # --------------------------------------------------------

    score = (
        prob_alto * 100
        + prob_medio * 50
        + prob_baixo * 15
    )

    score = round(
        float(score),
        2
    )

    # --------------------------------------------------------
    # RECOMENDAÇÃO
    # --------------------------------------------------------

    if nivel_risco == "ALTO":

        recomendacao = (
            "[RISCO ALTO] "
            "Operacao nao recomendada. "
            "Suspenda as atividades."
        )

    elif nivel_risco == "MEDIO":

        recomendacao = (
            "[RISCO MEDIO] "
            "Operacao requer avaliacao "
            "das condicoes."
        )

    else:

        recomendacao = (
            "[RISCO BAIXO] "
            "Operacao dentro das condicoes "
            "avaliadas pelo modelo."
        )

    return {
        "nivel_risco": nivel_risco,
        "score_risco": score,
        "prob_alto": round(
            float(prob_alto),
            4
        ),
        "prob_medio": round(
            float(prob_medio),
            4
        ),
        "prob_baixo": round(
            float(prob_baixo),
            4
        ),
        "recomendacao": recomendacao
    }


# ============================================================
# EXECUÇÃO
# ============================================================

if __name__ == "__main__":

    resultado = treinar_modelo()

    print("\n" + "=" * 70)
    print("TREINAMENTO CONCLUÍDO")
    print("=" * 70)

    print(
        f"Acurácia: "
        f"{resultado['accuracy']:.4f}"
    )

    print(
        f"Recall ALTO: "
        f"{resultado['recall_alto']:.4f}"
    )

    print(
        f"F1 ALTO: "
        f"{resultado['f1_alto']:.4f}"
    )

    print(
        f"MCC: "
        f"{resultado['mcc']:.4f}"
    )

    print(
        f"ROC AUC: "
        f"{resultado['roc_auc']:.4f}"
    )

    print(
        "\nArtefatos gerados em:"
    )

    print(
        f"  {MODEL_DIR}"
    )

    print(
        f"  {PRINT_DIR}"
    )
