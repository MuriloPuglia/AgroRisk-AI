# Prompt para Pessoa 1: Backend & Orquestração

## Contexto do Projeto

Você está trabalhando no **AgroRisk AI**, um sistema de previsão de risco de atolamento de máquinas agrícolas. O projeto já possui:
- Modelo Random Forest treinado (acurácia ~95%) em `models/random_forest_agrorisk.pkl`
- Dashboard Streamlit funcional em `dashboard/app.py`
- Banco de dados Oracle com tabelas criadas em `sql/create_tables.sql`
- Dataset com 300 registros em `data/dataset_agrorisk.csv`

## Sua Responsabilidade: Backend Python - API de Orquestração

Você é responsável por criar a **camada de backend que orquestra todo o fluxo de dados** do sistema, transformando o protótipo atual em uma solução integrada de produção.

---

## Objetivos da Sprint 3

Criar uma API REST em Python que:
1. Receba dados de operações agrícolas via POST
2. Valide e processe os dados recebidos
3. Persista os dados no banco Oracle
4. Acione o modelo ML para gerar previsões
5. Armazene os resultados (scores e alertas)
6. Retorne respostas padronizadas em JSON
7. Implemente tratamento de exceções robusto

---

## Estrutura de Diretórios Atual

```
AgroRisk-AI/
├── models/                    # Modelos ML serializados (.pkl)
├── data/                      # Datasets CSV
├── dashboard/                 # Dashboard Streamlit atual
├── python/                    # Scripts de geração de dados
├── sql/                       # Scripts SQL das tabelas
└── temp/prompts/             # Este arquivo
```

---

## Estrutura de Diretórios a Criar

```
AgroRisk-AI/
├── backend/                   # VOCÊ CRIARÁ ESTA PASTA
│   ├── app.py                # Aplicação FastAPI principal
│   ├── config.py             # Configurações (DB, variáveis de ambiente)
│   ├── models/               # Schemas Pydantic
│   │   ├── __init__.py
│   │   ├── request.py       # Modelos de entrada (requests)
│   │   └── response.py      # Modelos de saída (responses)
│   ├── services/             # Lógica de negócio
│   │   ├── __init__.py
│   │   ├── predicao.py      # Serviço de previsão ML
│   │   └── persistencia.py  # Serviço de banco de dados
│   ├── utils/                # Utilitários
│   │   ├── __init__.py
│   │   ├── validacao.py     # Validadores customizados
│   │   └── logger.py        # Sistema de logging
│   └── requirements.txt      # Dependências do backend
```

---

## Tarefas Detalhadas

### 1. Setup do Ambiente Backend

**Arquivo: `backend/requirements.txt`**
```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.0
pydantic-settings==2.1.0
oracledb==1.4.2
scikit-learn==1.3.2
pandas==2.1.4
numpy==1.26.2
python-dotenv==1.0.0
python-multipart==0.0.6
```

**Arquivo: `backend/.env.example`**
```env
# Configurações do Banco de Dados Oracle
ORACLE_USER=seu_usuario
ORACLE_PASSWORD=sua_senha
ORACLE_DSN=oracle.fiap.com.br:1521/ORCL
ORACLE_POOL_MIN=2
ORACLE_POOL_MAX=10

# Configurações da API
API_TITLE=AgroRisk AI API
API_VERSION=1.0.0
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO

# Caminhos dos modelos
MODEL_PATH=../models/random_forest_agrorisk.pkl
ENCODERS_PATH=../models/label_encoders.pkl
SCALER_PATH=../models/scaler.pkl
```

---

### 2. Configuração da Aplicação

**Arquivo: `backend/config.py`**

```python
"""
Configurações centralizadas da aplicação AgroRisk AI.
Utiliza Pydantic Settings para validação e gerenciamento de variáveis de ambiente.
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Configurações da aplicação carregadas de variáveis de ambiente."""
    
    # Banco de Dados Oracle
    oracle_user: str = Field(..., env="ORACLE_USER")
    oracle_password: str = Field(..., env="ORACLE_PASSWORD")
    oracle_dsn: str = Field(..., env="ORACLE_DSN")
    oracle_pool_min: int = Field(2, env="ORACLE_POOL_MIN")
    oracle_pool_max: int = Field(10, env="ORACLE_POOL_MAX")
    
    # API
    api_title: str = Field("AgroRisk AI API", env="API_TITLE")
    api_version: str = Field("1.0.0", env="API_VERSION")
    api_host: str = Field("0.0.0.0", env="API_HOST")
    api_port: int = Field(8000, env="API_PORT")
    log_level: str = Field("INFO", env="LOG_LEVEL")
    
    # Caminhos dos modelos ML
    model_path: Path = Field(Path("../models/random_forest_agrorisk.pkl"), env="MODEL_PATH")
    encoders_path: Path = Field(Path("../models/label_encoders.pkl"), env="ENCODERS_PATH")
    scaler_path: Path = Field(Path("../models/scaler.pkl"), env="SCALER_PATH")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

# Instância global das configurações
settings = Settings()
```

---

### 3. Modelos de Dados (Schemas Pydantic)

**Arquivo: `backend/models/request.py`**

```python
"""
Schemas Pydantic para validação de requisições da API.
Define os modelos de entrada com validações automáticas.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Literal
from datetime import datetime

class OperacaoAgricolaRequest(BaseModel):
    """
    Modelo para requisição de previsão de risco de atolamento.
    
    Todos os campos são validados automaticamente pelo Pydantic.
    """
    
    # Informações do equipamento
    equipamento: Literal["Trator", "Colheitadeira", "Pulverizador"] = Field(
        ..., 
        description="Tipo de equipamento agrícola"
    )
    peso_equipamento: int = Field(
        ..., 
        ge=5000, 
        le=15000,
        description="Peso do equipamento em kg"
    )
    tipo_pneu: Literal["padrao", "esteira", "alta_flutuacao"] = Field(
        ...,
        description="Tipo de pneu do equipamento"
    )
    
    # Condições climáticas
    chuva_72h: float = Field(
        ..., 
        ge=0.0, 
        le=150.0,
        description="Chuva acumulada nas últimas 72 horas em mm"
    )
    temperatura: float = Field(
        ..., 
        ge=10.0, 
        le=45.0,
        description="Temperatura ambiente em °C"
    )
    
    # Condições do solo
    tipo_solo: Literal["argiloso", "franco", "arenoso"] = Field(
        ...,
        description="Tipo de solo da área de operação"
    )
    umidade_solo: float = Field(
        ..., 
        ge=0.0, 
        le=100.0,
        description="Umidade do solo em %"
    )
    
    # Características do terreno
    declividade: float = Field(
        ..., 
        ge=0.0, 
        le=30.0,
        description="Declividade do terreno em graus"
    )
    distancia_agua: float = Field(
        ..., 
        ge=1.0, 
        le=2000.0,
        description="Distância do corpo d'água mais próximo em metros"
    )
    
    # Informações operacionais
    hora_operacao: int = Field(
        ..., 
        ge=6, 
        le=18,
        description="Hora do dia da operação (6-18h)"
    )
    historico_atolamentos: int = Field(
        ..., 
        ge=0, 
        le=20,
        description="Número de atolamentos históricos na área"
    )
    
    # Metadados (opcionais)
    fonte_dados: Literal["MANUAL", "IOT", "API"] = Field(
        default="MANUAL",
        description="Origem dos dados"
    )
    operador_id: str | None = Field(
        default=None,
        description="ID do operador (opcional)"
    )
    gleba_id: str | None = Field(
        default=None,
        description="ID da gleba (opcional)"
    )
    
    @field_validator("chuva_72h")
    @classmethod
    def validar_chuva(cls, v: float) -> float:
        """Valida valores extremos de chuva."""
        if v > 120:
            # Warning: valores muito altos podem indicar erro de sensor
            pass
        return v
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "equipamento": "Colheitadeira",
                "peso_equipamento": 12000,
                "tipo_pneu": "padrao",
                "chuva_72h": 85.5,
                "temperatura": 28.0,
                "tipo_solo": "argiloso",
                "umidade_solo": 78.5,
                "declividade": 8.5,
                "distancia_agua": 150.0,
                "hora_operacao": 14,
                "historico_atolamentos": 3,
                "fonte_dados": "IOT",
                "operador_id": "OP-001",
                "gleba_id": "GL-045"
            }
        }
    }
```

**Arquivo: `backend/models/response.py`**

```python
"""
Schemas Pydantic para respostas da API.
Define os modelos de saída padronizados.
"""

from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime

class PrevisaoRisco(BaseModel):
    """Resultado da previsão de risco."""
    
    score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Score de risco de 0 a 100"
    )
    nivel_risco: Literal["BAIXO", "MEDIO", "ALTO"] = Field(
        ...,
        description="Classificação do nível de risco"
    )
    probabilidade_baixo: float = Field(..., description="Probabilidade de risco baixo (%)")
    probabilidade_medio: float = Field(..., description="Probabilidade de risco médio (%)")
    probabilidade_alto: float = Field(..., description="Probabilidade de risco alto (%)")
    recomendacao: str = Field(..., description="Recomendação operacional")
    fatores_principais: list[str] = Field(
        default_factory=list,
        description="Principais fatores que influenciaram o score"
    )

class OperacaoResponse(BaseModel):
    """Resposta completa da API para uma operação."""
    
    success: bool = Field(..., description="Indica se a operação foi bem-sucedida")
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp da resposta"
    )
    operacao_id: str = Field(..., description="ID único da operação persistida no banco")
    previsao: PrevisaoRisco
    metadata: dict = Field(
        default_factory=dict,
        description="Metadados adicionais"
    )

class ErrorResponse(BaseModel):
    """Resposta de erro padronizada."""
    
    success: bool = Field(default=False)
    timestamp: datetime = Field(default_factory=datetime.now)
    error_type: str = Field(..., description="Tipo do erro")
    error_message: str = Field(..., description="Mensagem de erro")
    details: dict | None = Field(default=None, description="Detalhes adicionais")

class HealthResponse(BaseModel):
    """Resposta do health check."""
    
    status: Literal["healthy", "degraded", "unhealthy"]
    timestamp: datetime = Field(default_factory=datetime.now)
    version: str
    services: dict[str, str] = Field(
        description="Status de cada serviço (database, ml_model)"
    )
```

---

### 4. Serviço de Previsão (Machine Learning)

**Arquivo: `backend/services/predicao.py`**

```python
"""
Serviço de previsão de risco utilizando o modelo Random Forest treinado.
Encapsula toda a lógica de ML.
"""

import pickle
import numpy as np
from pathlib import Path
from typing import Dict, Any
from backend.config import settings
from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import PrevisaoRisco

class ServicoPredicao:
    """Gerencia o carregamento e execução do modelo de Machine Learning."""
    
    def __init__(self):
        """Inicializa o serviço carregando os modelos e encoders."""
        self.modelo = None
        self.encoders = None
        self.scaler = None
        self._carregar_artefatos()
    
    def _carregar_artefatos(self) -> None:
        """Carrega os artefatos do modelo ML do disco."""
        try:
            with open(settings.model_path, "rb") as f:
                self.modelo = pickle.load(f)
            
            with open(settings.encoders_path, "rb") as f:
                self.encoders = pickle.load(f)
            
            with open(settings.scaler_path, "rb") as f:
                self.scaler = pickle.load(f)
            
            print(f"✓ Modelo ML carregado com sucesso de {settings.model_path}")
        
        except FileNotFoundError as e:
            raise RuntimeError(
                f"Erro ao carregar artefatos do modelo: {e}. "
                "Certifique-se de que o modelo foi treinado."
            )
        except Exception as e:
            raise RuntimeError(f"Erro inesperado ao carregar modelo: {e}")
    
    def _preparar_features(self, dados: OperacaoAgricolaRequest) -> np.ndarray:
        """
        Prepara as features na ordem esperada pelo modelo e aplica encoding.
        
        Ordem das features:
        ['chuva_72h', 'umidade_solo', 'declividade', 'distancia_agua',
         'temperatura', 'tipo_solo', 'tipo_pneu', 'peso_equipamento',
         'hora_operacao', 'historico_atolamentos', 'equipamento']
        """
        
        # Aplicar Label Encoding nas variáveis categóricas
        tipo_solo_enc = self.encoders["tipo_solo"].transform([dados.tipo_solo])[0]
        tipo_pneu_enc = self.encoders["tipo_pneu"].transform([dados.tipo_pneu])[0]
        equipamento_enc = self.encoders["equipamento"].transform([dados.equipamento])[0]
        
        # Montar array na ordem correta
        features = np.array([[
            dados.chuva_72h,
            dados.umidade_solo,
            dados.declividade,
            dados.distancia_agua,
            dados.temperatura,
            tipo_solo_enc,
            tipo_pneu_enc,
            dados.peso_equipamento,
            dados.hora_operacao,
            dados.historico_atolamentos,
            equipamento_enc
        ]])
        
        # Aplicar escalonamento (StandardScaler)
        features_scaled = self.scaler.transform(features)
        
        return features_scaled
    
    def _calcular_score(self, probabilidades: Dict[str, float]) -> float:
        """
        Calcula o score de 0 a 100 baseado nas probabilidades.
        
        Fórmula: Score = (P(BAIXO) * 0) + (P(MEDIO) * 50) + (P(ALTO) * 100)
        """
        pesos = {"BAIXO": 0, "MEDIO": 50, "ALTO": 100}
        score = sum(probabilidades[nivel] / 100 * pesos[nivel] for nivel in pesos)
        return round(score, 1)
    
    def _gerar_recomendacao(self, nivel: str, score: float, dados: OperacaoAgricolaRequest) -> str:
        """Gera recomendação operacional baseada no nível de risco."""
        
        recomendacoes = {
            "ALTO": (
                f"⛔ OPERAÇÃO NÃO RECOMENDADA. "
                f"Score de risco: {score}/100. "
                f"Solo com umidade elevada ({dados.umidade_solo:.1f}%), "
                f"proximidade crítica de corpo d'água ({dados.distancia_agua:.0f}m) "
                f"e/ou condições climáticas adversas. "
                f"Recomenda-se suspender as atividades até melhora das condições ou "
                f"redirecionar para áreas de menor risco."
            ),
            "MEDIO": (
                f"⚠️ PROSSIGA COM CAUTELA. "
                f"Score de risco: {score}/100. "
                f"Condições limítrofes detectadas. "
                f"Monitore continuamente a umidade do solo, reduza a velocidade em áreas "
                f"de maior declividade ({dados.declividade:.1f}°) e considere o uso de "
                f"pneus de esteira ou alta flutuação. Evite áreas muito próximas de corpos d'água."
            ),
            "BAIXO": (
                f"✅ CONDIÇÕES FAVORÁVEIS PARA OPERAÇÃO. "
                f"Score de risco: {score}/100. "
                f"Parâmetros dentro da faixa segura. "
                f"Mantenha o monitoramento padrão dos sensores e verifique o histórico "
                f"recente da área antes de iniciar. Boa operação!"
            )
        }
        
        return recomendacoes[nivel]
    
    def _identificar_fatores_principais(
        self, 
        dados: OperacaoAgricolaRequest,
        importancias_modelo: np.ndarray
    ) -> list[str]:
        """
        Identifica os 3 fatores que mais contribuíram para o score.
        Baseado na feature importance do Random Forest.
        """
        
        features_nomes = [
            "chuva_72h", "umidade_solo", "declividade", "distancia_agua",
            "temperatura", "tipo_solo", "tipo_pneu", "peso_equipamento",
            "hora_operacao", "historico_atolamentos", "equipamento"
        ]
        
        # Ordenar por importância (maior para menor)
        indices_ordenados = np.argsort(importancias_modelo)[::-1]
        
        # Pegar os 3 mais importantes
        top_3 = [features_nomes[i] for i in indices_ordenados[:3]]
        
        # Traduzir para descrições amigáveis
        traducoes = {
            "chuva_72h": "Chuva acumulada (72h)",
            "umidade_solo": "Umidade do solo",
            "declividade": "Declividade do terreno",
            "distancia_agua": "Proximidade de corpos d'água",
            "temperatura": "Temperatura ambiente",
            "tipo_solo": f"Tipo de solo ({dados.tipo_solo})",
            "tipo_pneu": f"Tipo de pneu ({dados.tipo_pneu})",
            "peso_equipamento": "Peso do equipamento",
            "hora_operacao": "Horário da operação",
            "historico_atolamentos": "Histórico de atolamentos",
            "equipamento": f"Equipamento ({dados.equipamento})"
        }
        
        return [traducoes[f] for f in top_3]
    
    def prever(self, dados: OperacaoAgricolaRequest) -> PrevisaoRisco:
        """
        Executa a previsão de risco para uma operação agrícola.
        
        Args:
            dados: Dados da operação validados
        
        Returns:
            PrevisaoRisco com score, nível e recomendações
        
        Raises:
            RuntimeError: Se houver erro na predição
        """
        try:
            # 1. Preparar features
            X = self._preparar_features(dados)
            
            # 2. Executar predição
            classe_predita = self.modelo.predict(X)[0]
            probabilidades_raw = self.modelo.predict_proba(X)[0]
            
            # 3. Decodificar classe predita
            le_target = self.encoders["nivel_risco"]
            nivel_risco = le_target.inverse_transform([classe_predita])[0]
            
            # 4. Montar dicionário de probabilidades
            probabilidades = {
                le_target.inverse_transform([i])[0]: round(float(p) * 100, 1)
                for i, p in enumerate(probabilidades_raw)
            }
            
            # 5. Calcular score 0-100
            score = self._calcular_score(probabilidades)
            
            # 6. Gerar recomendação
            recomendacao = self._gerar_recomendacao(nivel_risco, score, dados)
            
            # 7. Identificar fatores principais
            fatores = self._identificar_fatores_principais(
                dados, 
                self.modelo.feature_importances_
            )
            
            # 8. Montar resposta
            return PrevisaoRisco(
                score=score,
                nivel_risco=nivel_risco,
                probabilidade_baixo=probabilidades.get("BAIXO", 0.0),
                probabilidade_medio=probabilidades.get("MEDIO", 0.0),
                probabilidade_alto=probabilidades.get("ALTO", 0.0),
                recomendacao=recomendacao,
                fatores_principais=fatores
            )
        
        except Exception as e:
            raise RuntimeError(f"Erro ao executar previsão: {str(e)}")

# Instância global do serviço (singleton)
servico_predicao = ServicoPredicao()
```

---

### 5. Serviço de Persistência (Banco de Dados Oracle)

**Arquivo: `backend/services/persistencia.py`**

```python
"""
Serviço de persistência de dados no Oracle.
Gerencia conexões, pool e operações de INSERT.
"""

import oracledb
from contextlib import contextmanager
from datetime import datetime
from typing import Dict, Any, Optional
from backend.config import settings
from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import PrevisaoRisco

class ServicoPersistencia:
    """Gerencia a persistência de dados no banco Oracle."""
    
    def __init__(self):
        """Inicializa o pool de conexões."""
        self.pool = None
        self._criar_pool()
    
    def _criar_pool(self) -> None:
        """Cria o pool de conexões com o banco Oracle."""
        try:
            self.pool = oracledb.create_pool(
                user=settings.oracle_user,
                password=settings.oracle_password,
                dsn=settings.oracle_dsn,
                min=settings.oracle_pool_min,
                max=settings.oracle_pool_max,
                increment=1,
                threaded=True
            )
            print(f"✓ Pool de conexões Oracle criado ({settings.oracle_pool_min}-{settings.oracle_pool_max})")
        
        except oracledb.DatabaseError as e:
            raise RuntimeError(f"Erro ao criar pool de conexões Oracle: {e}")
    
    @contextmanager
    def _obter_conexao(self):
        """Context manager para gerenciar conexões do pool."""
        conn = self.pool.acquire()
        try:
            yield conn
        finally:
            self.pool.release(conn)
    
    def testar_conexao(self) -> bool:
        """Testa a conectividade com o banco de dados."""
        try:
            with self._obter_conexao() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1 FROM DUAL")
                cursor.fetchone()
                cursor.close()
            return True
        except Exception:
            return False
    
    def persistir_operacao(
        self,
        dados: OperacaoAgricolaRequest,
        previsao: PrevisaoRisco
    ) -> str:
        """
        Persiste uma operação agrícola e sua previsão no banco.
        
        Insere em duas tabelas:
        - SENSORES_OPERACAO: dados brutos da operação
        - ALERTAS: resultado da previsão
        
        Args:
            dados: Dados da operação
            previsao: Resultado da previsão ML
        
        Returns:
            ID da operação gerada (TIMESTAMP como string)
        
        Raises:
            RuntimeError: Se houver erro na persistência
        """
        
        operacao_id = datetime.now().strftime("%Y%m%d%H%M%S%f")
        data_coleta = datetime.now()
        
        try:
            with self._obter_conexao() as conn:
                cursor = conn.cursor()
                
                # 1. Inserir em SENSORES_OPERACAO
                sql_sensores = """
                INSERT INTO SENSORES_OPERACAO (
                    ID_OPERACAO, EQUIPAMENTO, CHUVA_72H, UMIDADE_SOLO, DECLIVIDADE,
                    DISTANCIA_AGUA, TEMPERATURA, TIPO_SOLO, TIPO_PNEU, 
                    PESO_EQUIPAMENTO, HORA_OPERACAO, HIST_ATOLAMENTOS,
                    FONTE_DADOS, DATA_COLETA, NIVEL_RISCO, 
                    OPERADOR_ID, GLEBA_ID
                ) VALUES (
                    :1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13, :14, :15, :16, :17
                )
                """
                
                cursor.execute(sql_sensores, [
                    operacao_id,
                    dados.equipamento,
                    dados.chuva_72h,
                    dados.umidade_solo,
                    dados.declividade,
                    dados.distancia_agua,
                    dados.temperatura,
                    dados.tipo_solo,
                    dados.tipo_pneu,
                    dados.peso_equipamento,
                    dados.hora_operacao,
                    dados.historico_atolamentos,
                    dados.fonte_dados,
                    data_coleta,
                    previsao.nivel_risco,
                    dados.operador_id,
                    dados.gleba_id
                ])
                
                # 2. Inserir em ALERTAS
                sql_alertas = """
                INSERT INTO ALERTAS (
                    ID_ALERTA, ID_OPERACAO, SCORE_RISCO, 
                    PROB_BAIXO, PROB_MEDIO, PROB_ALTO,
                    NIVEL_RISCO, RECOMENDACAO, DATA_GERACAO
                ) VALUES (
                    :1, :2, :3, :4, :5, :6, :7, :8, :9
                )
                """
                
                alerta_id = f"ALT-{operacao_id}"
                
                cursor.execute(sql_alertas, [
                    alerta_id,
                    operacao_id,
                    previsao.score,
                    previsao.probabilidade_baixo,
                    previsao.probabilidade_medio,
                    previsao.probabilidade_alto,
                    previsao.nivel_risco,
                    previsao.recomendacao,
                    data_coleta
                ])
                
                # 3. Commit das transações
                conn.commit()
                cursor.close()
                
                print(f"✓ Operação {operacao_id} persistida com sucesso")
                return operacao_id
        
        except oracledb.DatabaseError as e:
            raise RuntimeError(f"Erro ao persistir operação no banco: {e}")
    
    def obter_estatisticas_risco(self) -> Dict[str, Any]:
        """
        Retorna estatísticas agregadas de risco das últimas 24h.
        Útil para dashboards e relatórios.
        """
        try:
            with self._obter_conexao() as conn:
                cursor = conn.cursor()
                
                sql = """
                SELECT 
                    NIVEL_RISCO,
                    COUNT(*) as QUANTIDADE,
                    AVG(UMIDADE_SOLO) as UMIDADE_MEDIA,
                    AVG(CHUVA_72H) as CHUVA_MEDIA
                FROM SENSORES_OPERACAO
                WHERE DATA_COLETA >= SYSDATE - 1
                GROUP BY NIVEL_RISCO
                ORDER BY 
                    CASE NIVEL_RISCO 
                        WHEN 'ALTO' THEN 1 
                        WHEN 'MEDIO' THEN 2 
                        WHEN 'BAIXO' THEN 3 
                    END
                """
                
                cursor.execute(sql)
                resultados = cursor.fetchall()
                cursor.close()
                
                stats = {
                    "total_operacoes": sum(r[1] for r in resultados),
                    "por_nivel": {}
                }
                
                for nivel, qtd, umid, chuva in resultados:
                    stats["por_nivel"][nivel] = {
                        "quantidade": qtd,
                        "umidade_media": round(float(umid), 1) if umid else None,
                        "chuva_media": round(float(chuva), 1) if chuva else None
                    }
                
                return stats
        
        except Exception as e:
            raise RuntimeError(f"Erro ao obter estatísticas: {e}")
    
    def fechar_pool(self) -> None:
        """Fecha o pool de conexões ao encerrar a aplicação."""
        if self.pool:
            self.pool.close()
            print("✓ Pool de conexões Oracle fechado")

# Instância global do serviço (singleton)
servico_persistencia = ServicoPersistencia()
```

---

### 6. Utilitários - Logger

**Arquivo: `backend/utils/logger.py`**

```python
"""
Sistema de logging estruturado para a aplicação.
"""

import logging
import sys
from datetime import datetime
from backend.config import settings

def configurar_logger(nome: str = "agrorisk") -> logging.Logger:
    """
    Configura o sistema de logging da aplicação.
    
    Args:
        nome: Nome do logger
    
    Returns:
        Logger configurado
    """
    
    logger = logging.getLogger(nome)
    logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # Handler para console
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.DEBUG)
    
    # Formato estruturado
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    
    return logger

# Logger global
logger = configurar_logger()
```

---

### 7. Aplicação FastAPI Principal

**Arquivo: `backend/app.py`**

```python
"""
API REST principal do AgroRisk AI.
Orquestra o fluxo de dados de ponta a ponta.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from datetime import datetime

from backend.config import settings
from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import (
    OperacaoResponse, 
    ErrorResponse, 
    HealthResponse
)
from backend.services.predicao import servico_predicao
from backend.services.persistencia import servico_persistencia
from backend.utils.logger import logger

# ─── Lifecycle ──────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação."""
    # Startup
    logger.info("Iniciando AgroRisk AI Backend...")
    logger.info(f"Versão: {settings.api_version}")
    logger.info("Serviços carregados com sucesso")
    
    yield
    
    # Shutdown
    logger.info("Encerrando aplicação...")
    servico_persistencia.fechar_pool()
    logger.info("Pool de conexões fechado")

# ─── Aplicação ──────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=(
        "API REST para previsão de risco de atolamento de máquinas agrícolas. "
        "Recebe dados operacionais, executa modelo Random Forest e persiste resultados."
    ),
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# ─── Middlewares ────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especificar origens permitidas
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Exception Handlers ─────────────────────────────────────────────────────

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handler para exceções HTTP."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error_type="HTTPException",
            error_message=exc.detail
        ).model_dump()
    )

@app.exception_handler(RuntimeError)
async def runtime_error_handler(request, exc):
    """Handler para erros de runtime."""
    logger.error(f"RuntimeError: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error_type="RuntimeError",
            error_message="Erro interno no processamento da requisição",
            details={"message": str(exc)}
        ).model_dump()
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handler genérico para exceções não tratadas."""
    logger.error(f"Unhandled Exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error_type="InternalServerError",
            error_message="Erro inesperado no servidor"
        ).model_dump()
    )

# ─── Rotas ──────────────────────────────────────────────────────────────────

@app.get("/", tags=["Root"])
async def root():
    """Rota raiz da API."""
    return {
        "service": settings.api_title,
        "version": settings.api_version,
        "status": "online",
        "timestamp": datetime.now().isoformat(),
        "docs": "/docs"
    }

@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check da aplicação.
    Verifica status de todos os serviços críticos.
    """
    
    # Testar conexão com banco
    db_status = "ok" if servico_persistencia.testar_conexao() else "error"
    
    # Testar modelo ML
    ml_status = "ok" if servico_predicao.modelo is not None else "error"
    
    # Status geral
    overall_status = "healthy" if all([
        db_status == "ok",
        ml_status == "ok"
    ]) else "unhealthy"
    
    return HealthResponse(
        status=overall_status,
        version=settings.api_version,
        services={
            "database": db_status,
            "ml_model": ml_status
        }
    )

@app.post(
    "/api/v1/previsao",
    response_model=OperacaoResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Previsão"],
    summary="Executar previsão de risco",
    description=(
        "Recebe dados de uma operação agrícola, executa o modelo de ML, "
        "persiste no banco e retorna o score de risco com recomendações."
    )
)
async def criar_previsao(operacao: OperacaoAgricolaRequest):
    """
    Endpoint principal: Fluxo completo de previsão de risco.
    
    Fluxo:
    1. Validação dos dados (automática via Pydantic)
    2. Execução do modelo Random Forest
    3. Persistência no Oracle (SENSORES_OPERACAO + ALERTAS)
    4. Retorno da resposta com score e recomendações
    """
    
    try:
        logger.info(
            f"Nova requisição recebida: {operacao.equipamento} | "
            f"Fonte: {operacao.fonte_dados}"
        )
        
        # 1. Executar previsão ML
        previsao = servico_predicao.prever(operacao)
        logger.info(
            f"Previsão calculada: {previsao.nivel_risco} | "
            f"Score: {previsao.score}"
        )
        
        # 2. Persistir no banco
        operacao_id = servico_persistencia.persistir_operacao(operacao, previsao)
        logger.info(f"Operação persistida: {operacao_id}")
        
        # 3. Montar resposta
        resposta = OperacaoResponse(
            success=True,
            operacao_id=operacao_id,
            previsao=previsao,
            metadata={
                "fonte_dados": operacao.fonte_dados,
                "equipamento": operacao.equipamento,
                "operador_id": operacao.operador_id,
                "gleba_id": operacao.gleba_id
            }
        )
        
        logger.info(f"Resposta enviada com sucesso: {operacao_id}")
        return resposta
    
    except RuntimeError as e:
        logger.error(f"Erro no processamento: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@app.get(
    "/api/v1/estatisticas",
    tags=["Analytics"],
    summary="Obter estatísticas de risco",
    description="Retorna estatísticas agregadas das operações nas últimas 24 horas"
)
async def obter_estatisticas():
    """Retorna estatísticas agregadas de risco."""
    try:
        stats = servico_persistencia.obter_estatisticas_risco()
        return {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "periodo": "últimas 24 horas",
            "dados": stats
        }
    except RuntimeError as e:
        logger.error(f"Erro ao obter estatísticas: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao obter estatísticas do banco"
        )

# ─── Main ───────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "backend.app:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,
        log_level=settings.log_level.lower()
    )
```

---

## Como Executar

### 1. Setup inicial

```bash
cd AgroRisk-AI
mkdir backend
cd backend

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com suas credenciais Oracle
```

### 2. Executar a API

```bash
# Modo desenvolvimento (com reload automático)
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000

# Ou usando o script direto
python -m backend.app
```

### 3. Acessar a documentação

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### 4. Testar a API

```bash
curl -X POST "http://localhost:8000/api/v1/previsao" \
  -H "Content-Type: application/json" \
  -d '{
    "equipamento": "Colheitadeira",
    "peso_equipamento": 12000,
    "tipo_pneu": "padrao",
    "chuva_72h": 85.5,
    "temperatura": 28.0,
    "tipo_solo": "argiloso",
    "umidade_solo": 78.5,
    "declividade": 8.5,
    "distancia_agua": 150.0,
    "hora_operacao": 14,
    "historico_atolamentos": 3,
    "fonte_dados": "IOT"
  }'
```

---

## Checklist de Entregas

- [ ] Estrutura de diretórios `backend/` criada
- [ ] Arquivo `requirements.txt` com todas as dependências
- [ ] `config.py` com gerenciamento de variáveis de ambiente
- [ ] Schemas Pydantic (request.py e response.py)
- [ ] Serviço de previsão ML (`services/predicao.py`)
- [ ] Serviço de persistência Oracle (`services/persistencia.py`)
- [ ] Sistema de logging (`utils/logger.py`)
- [ ] Aplicação FastAPI completa (`app.py`)
- [ ] Tratamento de exceções robusto
- [ ] Health check implementado
- [ ] Documentação Swagger gerada automaticamente
- [ ] Testes manuais com cURL ou Postman
- [ ] README específico do backend explicando:
  - Como configurar variáveis de ambiente
  - Como executar a API
  - Endpoints disponíveis
  - Exemplos de requisições

---

## Critérios de Avaliação

1. **Funcionalidade** (40%):
   - API recebe requisições, valida dados e retorna respostas corretas
   - Integração com modelo ML funciona
   - Persistência no Oracle funciona

2. **Arquitetura** (30%):
   - Separação clara de responsabilidades (models, services, utils)
   - Uso correto de injeção de dependências
   - Padrões de projeto aplicados (Factory, Singleton)

3. **Robustez** (20%):
   - Tratamento de exceções em todos os pontos críticos
   - Validação de entrada rigorosa
   - Logs estruturados e informativos

4. **Documentação** (10%):
   - Docstrings em todas as funções
   - README do backend completo
   - Swagger UI acessível e autoexplicativo

---

## Recursos Adicionais

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Pydantic Docs](https://docs.pydantic.dev/)
- [Oracle Python Driver](https://python-oracledb.readthedocs.io/)
- [Scikit-learn Model Persistence](https://scikit-learn.org/stable/model_persistence.html)

---

Boa sorte! 🚀
