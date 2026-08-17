# Prompt para Pessoa 3: Integração de Fontes de Dados

## Contexto do Projeto

Você está trabalhando no **AgroRisk AI**, um sistema de previsão de risco de atolamento de máquinas agrícolas. O projeto já possui:
- Dashboard Streamlit com simulação básica de sensores IoT
- Modelo Random Forest treinado
- Banco Oracle estruturado
- Backend API sendo desenvolvido

## Sua Responsabilidade: Integração com Fontes de Dados

Você é responsável por **criar os módulos de integração com fontes externas de dados** (APIs climáticas, simuladores IoT, validadores de entrada) e garantir a consistência e qualidade dos dados que alimentam o sistema.

---

## Objetivos da Sprint 3

1. **Implementar cliente para APIs climáticas** (Open-Meteo e INMET)
2. **Criar simulador realista de sensores IoT** (telemetria agrícola)
3. **Desenvolver validadores de consistência** para dados recebidos
4. **Implementar sistema de cache** para APIs externas
5. **Criar pipeline de normalização** de dados de múltiplas fontes
6. **Documentar contrato de dados** esperados pelo sistema

---

## Estrutura de Diretórios a Criar

```
AgroRisk-AI/
├── integracao/                       # VOCÊ CRIARÁ ESTA PASTA
│   ├── __init__.py
│   ├── apis/                         # Clientes de APIs externas
│   │   ├── __init__.py
│   │   ├── open_meteo.py            # API Open-Meteo (clima)
│   │   ├── inmet.py                 # API INMET (opcional)
│   │   └── base_client.py           # Cliente base reutilizável
│   ├── simuladores/                  # Simuladores de dados
│   │   ├── __init__.py
│   │   ├── iot_sensores.py          # Simulador de sensores IoT
│   │   ├── gps_localizacao.py       # Simulador GPS
│   │   └── equipamentos.py          # Simulador de telemetria
│   ├── validadores/                  # Validação de dados
│   │   ├── __init__.py
│   │   ├── clima.py                 # Validadores de dados climáticos
│   │   ├── solo.py                  # Validadores de dados de solo
│   │   └── equipamento.py           # Validadores de equipamento
│   ├── normalizacao/                 # Normalização multi-fonte
│   │   ├── __init__.py
│   │   ├── transformadores.py       # Transformadores de dados
│   │   └── unificador.py            # Unificador de schemas
│   ├── cache/                        # Sistema de cache
│   │   ├── __init__.py
│   │   └── cache_manager.py         # Gerenciador de cache
│   └── config/                       # Configurações
│       ├── __init__.py
│       └── fontes.yaml              # Config de fontes de dados
│
├── tests/                            # VOCÊ CRIARÁ ESTA PASTA
│   └── test_integracao.py           # Testes de integração
│
└── docs/
    └── contrato_dados.md            # Contrato de dados
```

---

## Tarefas Detalhadas

### 1. Cliente Base para APIs Externas

**Arquivo: `integracao/apis/base_client.py`**

```python
"""
Cliente base para APIs externas com retry, timeout e cache.
"""

import requests
import time
from typing import Dict, Any, Optional
from functools import wraps
from datetime import datetime, timedelta
import json
import hashlib

class APIClientBase:
    """Classe base para clientes de APIs externas."""
    
    def __init__(
        self,
        base_url: str,
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        cache_ttl_minutes: int = 60
    ):
        """
        Inicializa o cliente base.
        
        Args:
            base_url: URL base da API
            timeout: Timeout em segundos
            max_retries: Número máximo de tentativas
            retry_delay: Delay entre tentativas em segundos
            cache_ttl_minutes: TTL do cache em minutos
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.cache_ttl = timedelta(minutes=cache_ttl_minutes)
        self.cache = {}  # Cache simples em memória
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'AgroRisk-AI/1.0',
            'Accept': 'application/json'
        })
    
    def _generate_cache_key(self, url: str, params: Dict) -> str:
        """Gera chave de cache baseada na URL e parâmetros."""
        cache_string = f"{url}:{json.dumps(params, sort_keys=True)}"
        return hashlib.md5(cache_string.encode()).hexdigest()
    
    def _get_from_cache(self, cache_key: str) -> Optional[Any]:
        """Recupera dado do cache se ainda válido."""
        if cache_key in self.cache:
            cached_data, timestamp = self.cache[cache_key]
            if datetime.now() - timestamp < self.cache_ttl:
                print(f"✓ Cache hit: {cache_key[:8]}...")
                return cached_data
            else:
                del self.cache[cache_key]
        return None
    
    def _save_to_cache(self, cache_key: str, data: Any) -> None:
        """Salva dado no cache."""
        self.cache[cache_key] = (data, datetime.now())
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Faz requisição HTTP com retry e cache.
        
        Args:
            method: Método HTTP (GET, POST, etc)
            endpoint: Endpoint da API
            params: Query parameters
            data: Body data (para POST)
            use_cache: Se deve usar cache
        
        Returns:
            Resposta JSON da API
        
        Raises:
            APIException: Se a requisição falhar após todas as tentativas
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        params = params or {}
        
        # Verificar cache
        if use_cache and method == 'GET':
            cache_key = self._generate_cache_key(url, params)
            cached_result = self._get_from_cache(cache_key)
            if cached_result is not None:
                return cached_result
        
        # Tentar requisição com retry
        last_exception = None
        for attempt in range(self.max_retries):
            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    params=params,
                    json=data,
                    timeout=self.timeout
                )
                response.raise_for_status()
                result = response.json()
                
                # Salvar no cache
                if use_cache and method == 'GET':
                    cache_key = self._generate_cache_key(url, params)
                    self._save_to_cache(cache_key, result)
                
                return result
            
            except requests.exceptions.Timeout as e:
                last_exception = e
                print(f"⚠ Timeout na tentativa {attempt + 1}/{self.max_retries}")
            
            except requests.exceptions.HTTPError as e:
                # Não fazer retry em erros 4xx (client error)
                if 400 <= e.response.status_code < 500:
                    raise APIException(
                        f"Erro do cliente: {e.response.status_code} - {e.response.text}"
                    )
                last_exception = e
                print(f"⚠ HTTP Error na tentativa {attempt + 1}/{self.max_retries}: {e}")
            
            except requests.exceptions.RequestException as e:
                last_exception = e
                print(f"⚠ Request Error na tentativa {attempt + 1}/{self.max_retries}: {e}")
            
            # Aguardar antes da próxima tentativa
            if attempt < self.max_retries - 1:
                time.sleep(self.retry_delay * (attempt + 1))  # Backoff exponencial
        
        # Se chegou aqui, todas as tentativas falharam
        raise APIException(
            f"Falha após {self.max_retries} tentativas: {last_exception}"
        )
    
    def get(self, endpoint: str, params: Optional[Dict] = None, use_cache: bool = True) -> Dict:
        """Faz requisição GET."""
        return self._make_request('GET', endpoint, params=params, use_cache=use_cache)
    
    def post(self, endpoint: str, data: Dict) -> Dict:
        """Faz requisição POST."""
        return self._make_request('POST', endpoint, data=data, use_cache=False)


class APIException(Exception):
    """Exceção personalizada para erros de API."""
    pass
```

---

### 2. Cliente Open-Meteo (API Climática)

**Arquivo: `integracao/apis/open_meteo.py`**

```python
"""
Cliente para API Open-Meteo - dados climáticos gratuitos.
Docs: https://open-meteo.com/en/docs
"""

from typing import Dict, Tuple, Optional
from datetime import datetime, timedelta
from integracao.apis.base_client import APIClientBase, APIException

class OpenMeteoClient(APIClientBase):
    """Cliente para API Open-Meteo."""
    
    def __init__(self):
        super().__init__(
            base_url="https://api.open-meteo.com/v1",
            timeout=15,
            max_retries=3,
            cache_ttl_minutes=30  # Dados climáticos mudam lentamente
        )
    
    def obter_dados_localizacao(
        self,
        latitude: float,
        longitude: float,
        incluir_historico_72h: bool = True
    ) -> Dict:
        """
        Obtém dados climáticos para uma localização específica.
        
        Args:
            latitude: Latitude da localização (-90 a 90)
            longitude: Longitude da localização (-180 a 180)
            incluir_historico_72h: Se deve incluir histórico de 72h
        
        Returns:
            Dict com dados climáticos normalizados
        
        Exemplo de uso:
            >>> client = OpenMeteoClient()
            >>> dados = client.obter_dados_localizacao(-23.5505, -46.6333)
            >>> print(dados['temperatura_atual'])
            28.5
        """
        
        # Validar coordenadas
        if not (-90 <= latitude <= 90):
            raise ValueError(f"Latitude inválida: {latitude}")
        if not (-180 <= longitude <= 180):
            raise ValueError(f"Longitude inválida: {longitude}")
        
        # Parâmetros da API
        params = {
            'latitude': latitude,
            'longitude': longitude,
            'current': 'temperature_2m,relative_humidity_2m,precipitation,soil_moisture_0_to_1cm',
            'timezone': 'America/Sao_Paulo',
            'forecast_days': 1
        }
        
        # Incluir histórico se solicitado
        if incluir_historico_72h:
            data_fim = datetime.now()
            data_inicio = data_fim - timedelta(days=3)
            params['start_date'] = data_inicio.strftime('%Y-%m-%d')
            params['end_date'] = data_fim.strftime('%Y-%m-%d')
            params['hourly'] = 'precipitation'
        
        try:
            response = self.get('forecast', params=params)
            return self._normalizar_resposta(response, incluir_historico_72h)
        
        except APIException as e:
            raise APIException(f"Erro ao obter dados climáticos: {e}")
    
    def _normalizar_resposta(self, response: Dict, incluir_historico: bool) -> Dict:
        """
        Normaliza a resposta da API para o formato esperado pelo AgroRisk.
        
        Args:
            response: Resposta bruta da API
            incluir_historico: Se histórico foi incluído
        
        Returns:
            Dados normalizados
        """
        current = response.get('current', {})
        
        # Dados atuais
        dados_normalizados = {
            'temperatura_atual': current.get('temperature_2m'),
            'umidade_relativa': current.get('relative_humidity_2m'),
            'precipitacao_atual': current.get('precipitation', 0),
            'umidade_solo_superficial': current.get('soil_moisture_0_to_1cm'),
            'timestamp': current.get('time'),
            'fonte': 'open-meteo'
        }
        
        # Calcular chuva acumulada 72h
        if incluir_historico and 'hourly' in response:
            hourly = response['hourly']
            precipitacoes = hourly.get('precipitation', [])
            # Somar últimas 72 horas (72 leituras horárias)
            chuva_72h = sum(p for p in precipitacoes[-72:] if p is not None)
            dados_normalizados['chuva_72h'] = round(chuva_72h, 2)
        else:
            dados_normalizados['chuva_72h'] = None
        
        # Estimar umidade do solo baseada em chuva recente e umidade relativa
        # (quando dados diretos não disponíveis)
        if dados_normalizados.get('umidade_solo_superficial') is None:
            umidade_estimada = self._estimar_umidade_solo(
                dados_normalizados['chuva_72h'],
                dados_normalizados['umidade_relativa']
            )
            dados_normalizados['umidade_solo_estimada'] = umidade_estimada
        
        return dados_normalizados
    
    def _estimar_umidade_solo(
        self,
        chuva_72h: Optional[float],
        umidade_relativa: Optional[float]
    ) -> Optional[float]:
        """
        Estima umidade do solo baseada em chuva e umidade relativa.
        
        Fórmula simplificada:
        Umidade_Solo ≈ (Chuva_72h * 0.4) + (Umidade_Relativa * 0.3)
        
        Args:
            chuva_72h: Chuva acumulada em mm
            umidade_relativa: Umidade relativa do ar em %
        
        Returns:
            Umidade estimada do solo em % (0-100)
        """
        if chuva_72h is None or umidade_relativa is None:
            return None
        
        # Pesos empíricos
        umidade_estimada = (chuva_72h * 0.4) + (umidade_relativa * 0.3)
        
        # Limitar entre 0-100
        umidade_estimada = max(0, min(100, umidade_estimada))
        
        return round(umidade_estimada, 1)
    
    def obter_coordenadas_cidade(self, cidade: str, estado: str) -> Tuple[float, float]:
        """
        Obtém coordenadas de uma cidade (geocoding).
        
        Args:
            cidade: Nome da cidade
            estado: UF do estado (ex: 'SP', 'MG')
        
        Returns:
            Tupla (latitude, longitude)
        
        Exemplo:
            >>> client = OpenMeteoClient()
            >>> lat, lon = client.obter_coordenadas_cidade('São Paulo', 'SP')
            >>> print(lat, lon)
            -23.5505 -46.6333
        """
        params = {
            'name': cidade,
            'count': 1,
            'language': 'pt',
            'format': 'json'
        }
        
        try:
            response = self.get(
                'https://geocoding-api.open-meteo.com/v1/search',
                params=params,
                use_cache=True
            )
            
            if not response.get('results'):
                raise APIException(f"Cidade não encontrada: {cidade}/{estado}")
            
            result = response['results'][0]
            return result['latitude'], result['longitude']
        
        except Exception as e:
            raise APIException(f"Erro ao obter coordenadas: {e}")


# ─── Exemplo de uso ─────────────────────────────────────────────────────

if __name__ == "__main__":
    # Teste do cliente
    client = OpenMeteoClient()
    
    # Coordenadas de exemplo (Campinas, SP - região agrícola)
    LAT, LON = -22.9099, -47.0626
    
    print(f"Obtendo dados climáticos para lat={LAT}, lon={LON}...")
    dados = client.obter_dados_localizacao(LAT, LON)
    
    print("\nDados obtidos:")
    print(f"  Temperatura: {dados['temperatura_atual']}°C")
    print(f"  Umidade relativa: {dados['umidade_relativa']}%")
    print(f"  Chuva 72h: {dados['chuva_72h']}mm")
    print(f"  Umidade solo: {dados.get('umidade_solo_superficial', dados.get('umidade_solo_estimada'))}%")
```

---

### 3. Simulador de Sensores IoT

**Arquivo: `integracao/simuladores/iot_sensores.py`**

```python
"""
Simulador realista de sensores IoT agrícolas.
Gera leituras sintéticas coerentes com física e agronomia.
"""

import random
import math
from typing import Dict, Literal
from datetime import datetime
from dataclasses import dataclass

@dataclass
class ConfigSensor:
    """Configuração de um sensor."""
    nome: str
    unidade: str
    min_valor: float
    max_valor: float
    ruido_pct: float = 2.0  # % de ruído nas leituras
    deriva_temporal: float = 0.1  # Deriva ao longo do tempo

class SimuladorIoT:
    """
    Simulador de rede de sensores IoT agrícolas.
    
    Simula:
    - Sensor de umidade do solo (capacitivo)
    - Sensor de temperatura (termistor)
    - Sensor de declividade (acelerômetro/inclinômetro)
    - GPS (lat/lon/altitude)
    """
    
    def __init__(self, seed: int = None):
        """
        Inicializa o simulador.
        
        Args:
            seed: Seed para reprodutibilidade
        """
        if seed:
            random.seed(seed)
        
        self.estado_interno = {
            'umidade_base': 50.0,
            'temp_base': 28.0,
            'ultima_leitura': None
        }
    
    def ler_sensor_umidade(
        self,
        tipo_solo: Literal["argiloso", "franco", "arenoso"],
        chuva_recente_mm: float = 0.0
    ) -> float:
        """
        Simula leitura de sensor de umidade do solo.
        
        Física:
        - Solo argiloso retém mais água (40-80%)
        - Solo arenoso drena rápido (10-50%)
        - Chuva aumenta umidade proporcionalmente
        
        Args:
            tipo_solo: Tipo de solo
            chuva_recente_mm: Chuva nas últimas horas
        
        Returns:
            Umidade do solo em % (0-100)
        """
        
        # Faixas base por tipo de solo
        faixas = {
            "argiloso": (40, 80),
            "franco": (30, 65),
            "arenoso": (10, 50)
        }
        
        min_umid, max_umid = faixas[tipo_solo]
        
        # Umidade base
        umidade = random.uniform(min_umid, max_umid)
        
        # Efeito da chuva recente
        if chuva_recente_mm > 0:
            incremento_chuva = min(chuva_recente_mm * 0.5, 30)  # Máx +30%
            umidade = min(100, umidade + incremento_chuva)
        
        # Adicionar ruído do sensor (±2%)
        ruido = random.uniform(-2, 2)
        umidade += ruido
        
        # Limitar entre 0-100
        umidade = max(0, min(100, umidade))
        
        return round(umidade, 1)
    
    def ler_sensor_temperatura(
        self,
        hora_do_dia: int,
        estacao: Literal["verao", "inverno", "primavera", "outono"] = "verao"
    ) -> float:
        """
        Simula leitura de sensor de temperatura.
        
        Considera:
        - Variação diurna (mais quente 12-15h)
        - Estação do ano
        
        Args:
            hora_do_dia: Hora (0-23)
            estacao: Estação do ano
        
        Returns:
            Temperatura em °C
        """
        
        # Temperatura base por estação
        temp_base = {
            "verao": 32,
            "outono": 26,
            "inverno": 22,
            "primavera": 28
        }[estacao]
        
        # Variação diurna (senoidal)
        # Pico às 14h, mínimo às 5h
        angulo = ((hora_do_dia - 5) / 24) * 2 * math.pi
        variacao_diurna = 6 * math.sin(angulo)  # Amplitude de 6°C
        
        temperatura = temp_base + variacao_diurna
        
        # Ruído do sensor
        temperatura += random.uniform(-0.5, 0.5)
        
        return round(temperatura, 1)
    
    def ler_sensor_declividade(
        self,
        declividade_real: float
    ) -> float:
        """
        Simula leitura de inclinômetro (sensor de declividade).
        
        Args:
            declividade_real: Declividade real do terreno em graus
        
        Returns:
            Leitura do sensor em graus (com pequeno ruído)
        """
        
        # Acelerômetros têm precisão de ±0.5°
        ruido = random.uniform(-0.5, 0.5)
        leitura = declividade_real + ruido
        
        return round(max(0, leitura), 1)
    
    def ler_gps(
        self,
        lat_base: float,
        lon_base: float,
        corpo_agua_proximo_m: float
    ) -> Dict:
        """
        Simula leitura de GPS com cálculo de distância até corpo d'água.
        
        Args:
            lat_base: Latitude base
            lon_base: Longitude base
            corpo_agua_proximo_m: Distância real até água
        
        Returns:
            Dict com lat, lon, distância_agua
        """
        
        # GPS tem precisão de ~3-5m (erro de ruído)
        lat_erro = random.uniform(-0.00005, 0.00005)  # ~5m
        lon_erro = random.uniform(-0.00005, 0.00005)
        
        # Simular pequena deriva na distância até água
        distancia_erro = random.uniform(-10, 10)
        distancia_agua = max(1, corpo_agua_proximo_m + distancia_erro)
        
        return {
            'latitude': round(lat_base + lat_erro, 6),
            'longitude': round(lon_base + lon_erro, 6),
            'distancia_agua_m': round(distancia_agua, 1),
            'precisao_m': random.uniform(3, 5),
            'satelites': random.randint(8, 12)
        }
    
    def ler_telemetria_equipamento(
        self,
        equipamento: Literal["Trator", "Colheitadeira", "Pulverizador"]
    ) -> Dict:
        """
        Simula telemetria embarcada do equipamento.
        
        Args:
            equipamento: Tipo de equipamento
        
        Returns:
            Dict com peso, status, etc
        """
        
        # Pesos típicos (kg)
        pesos = {
            "Trator": random.randint(7000, 9000),
            "Colheitadeira": random.randint(11000, 14000),
            "Pulverizador": random.randint(5000, 7000)
        }
        
        # Tipo de pneu mais comum por equipamento
        pneus_comuns = {
            "Trator": ["padrao", "esteira"],
            "Colheitadeira": ["padrao", "alta_flutuacao"],
            "Pulverizador": ["padrao"]
        }
        
        return {
            'equipamento': equipamento,
            'peso_kg': pesos[equipamento],
            'tipo_pneu': random.choice(pneus_comuns[equipamento]),
            'velocidade_kmh': round(random.uniform(3, 8), 1),
            'rpm_motor': random.randint(1400, 1900),
            'nivel_combustivel_pct': random.randint(30, 95),
            'horas_operacao': random.randint(100, 5000),
            'status': random.choice(['OPERANDO', 'OPERANDO', 'OPERANDO', 'PARADO'])
        }
    
    def simular_cenario_completo(
        self,
        cenario: Literal["critico", "moderado", "seguro", "aleatorio"]
    ) -> Dict:
        """
        Simula um cenário completo com todas as leituras de sensores.
        
        Args:
            cenario: Tipo de cenário a simular
        
        Returns:
            Dict com todas as leituras dos sensores
        """
        
        # Definir parâmetros base do cenário
        if cenario == "critico":
            tipo_solo = "argiloso"
            chuva_72h = random.uniform(80, 120)
            declividade = random.uniform(12, 20)
            distancia_agua = random.uniform(20, 80)
            hora = random.randint(13, 16)  # Hora quente
        
        elif cenario == "moderado":
            tipo_solo = random.choice(["argiloso", "franco"])
            chuva_72h = random.uniform(40, 75)
            declividade = random.uniform(5, 12)
            distancia_agua = random.uniform(100, 350)
            hora = random.randint(10, 15)
        
        elif cenario == "seguro":
            tipo_solo = random.choice(["franco", "arenoso"])
            chuva_72h = random.uniform(0, 35)
            declividade = random.uniform(0, 5)
            distancia_agua = random.uniform(400, 1000)
            hora = random.randint(8, 12)
        
        else:  # aleatorio
            tipo_solo = random.choice(["argiloso", "franco", "arenoso"])
            chuva_72h = random.uniform(0, 120)
            declividade = random.uniform(0, 20)
            distancia_agua = random.uniform(20, 1000)
            hora = random.randint(8, 17)
        
        # Simular todas as leituras
        equipamento_tipo = random.choice(["Trator", "Colheitadeira", "Pulverizador"])
        
        dados_simulados = {
            # Sensores IoT
            'umidade_solo': self.ler_sensor_umidade(tipo_solo, chuva_72h / 3),  # Chuva recente
            'temperatura': self.ler_sensor_temperatura(hora, "verao"),
            'declividade': self.ler_sensor_declividade(declividade),
            
            # GPS e localização
            'gps': self.ler_gps(-22.9099, -47.0626, distancia_agua),
            'distancia_agua': distancia_agua,
            
            # Dados climáticos (API ou histórico)
            'chuva_72h': round(chuva_72h, 1),
            
            # Dados do equipamento
            'telemetria_equipamento': self.ler_telemetria_equipamento(equipamento_tipo),
            
            # Dados manuais/cadastrais
            'tipo_solo': tipo_solo,
            'hora_operacao': hora,
            'historico_atolamentos': random.randint(0, 5),
            
            # Metadados
            'timestamp': datetime.now().isoformat(),
            'cenario_simulado': cenario,
            'fonte_dados': 'IOT'
        }
        
        return dados_simulados


# ─── Exemplo de uso ─────────────────────────────────────────────────────

if __name__ == "__main__":
    simulador = SimuladorIoT(seed=42)
    
    print("=== SIMULAÇÃO DE CENÁRIO CRÍTICO ===\n")
    cenario_critico = simulador.simular_cenario_completo("critico")
    
    print(f"Umidade do solo: {cenario_critico['umidade_solo']}%")
    print(f"Temperatura: {cenario_critico['temperatura']}°C")
    print(f"Declividade: {cenario_critico['declividade']}°")
    print(f"Distância da água: {cenario_critico['distancia_agua']:.1f}m")
    print(f"Chuva 72h: {cenario_critico['chuva_72h']}mm")
    print(f"Equipamento: {cenario_critico['telemetria_equipamento']['equipamento']}")
    print(f"Tipo de solo: {cenario_critico['tipo_solo']}")
```

---

### 4. Validadores de Consistência

**Arquivo: `integracao/validadores/clima.py`**

```python
"""
Validadores de dados climáticos.
Verifica consistência física e lógica dos dados.
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass

@dataclass
class ResultadoValidacao:
    """Resultado de uma validação."""
    valido: bool
    erros: List[str]
    avisos: List[str]

class ValidadorClima:
    """Valida dados climáticos e ambientais."""
    
    # Limites físicos plausíveis para região agrícola brasileira
    LIMITES = {
        'chuva_72h': (0, 200),  # mm
        'temperatura': (-5, 45),  # °C
        'umidade_relativa': (10, 100),  # %
        'umidade_solo': (0, 100),  # %
        'velocidade_vento': (0, 150),  # km/h
    }
    
    @staticmethod
    def validar_chuva_acumulada(chuva_72h: float) -> ResultadoValidacao:
        """
        Valida chuva acumulada em 72h.
        
        Regras:
        - Deve estar entre 0-200mm
        - Valores > 120mm geram aviso (condições extremas)
        """
        erros = []
        avisos = []
        
        if not (0 <= chuva_72h <= 200):
            erros.append(
                f"Chuva 72h fora da faixa esperada: {chuva_72h}mm "
                f"(esperado: 0-200mm)"
            )
        
        if chuva_72h > 120:
            avisos.append(
                f"Chuva extrema detectada ({chuva_72h}mm). "
                "Possível evento meteorológico intenso."
            )
        
        return ResultadoValidacao(
            valido=len(erros) == 0,
            erros=erros,
            avisos=avisos
        )
    
    @staticmethod
    def validar_temperatura(temperatura: float, hora: int = None) -> ResultadoValidacao:
        """
        Valida temperatura ambiente.
        
        Regras:
        - Deve estar entre -5°C e 45°C
        - Verificar coerência com hora do dia
        """
        erros = []
        avisos = []
        
        if not (-5 <= temperatura <= 45):
            erros.append(
                f"Temperatura fora da faixa: {temperatura}°C "
                f"(esperado: -5 a 45°C)"
            )
        
        # Se hora fornecida, validar coerência
        if hora is not None:
            if 6 <= hora <= 18:  # Período diurno
                if temperatura < 15:
                    avisos.append(
                        f"Temperatura baixa ({temperatura}°C) para "
                        f"período diurno (hora={hora}h)"
                    )
            else:  # Período noturno
                if temperatura > 35:
                    avisos.append(
                        f"Temperatura alta ({temperatura}°C) para "
                        f"período noturno (hora={hora}h)"
                    )
        
        return ResultadoValidacao(
            valido=len(erros) == 0,
            erros=erros,
            avisos=avisos
        )
    
    @staticmethod
    def validar_umidade_solo(
        umidade_solo: float,
        tipo_solo: str,
        chuva_72h: float = None
    ) -> ResultadoValidacao:
        """
        Valida umidade do solo.
        
        Regras:
        - Deve estar entre 0-100%
        - Solo argiloso deve ter umidade > arenoso
        - Umidade deve ser coerente com chuva recente
        """
        erros = []
        avisos = []
        
        if not (0 <= umidade_solo <= 100):
            erros.append(
                f"Umidade do solo fora da faixa: {umidade_solo}% "
                f"(esperado: 0-100%)"
            )
        
        # Validar coerência com tipo de solo
        if tipo_solo == "arenoso" and umidade_solo > 70:
            avisos.append(
                f"Umidade muito alta ({umidade_solo}%) para solo arenoso. "
                "Solos arenosos drenam rapidamente."
            )
        
        if tipo_solo == "argiloso" and umidade_solo < 20 and (chuva_72h or 0) > 50:
            avisos.append(
                f"Umidade baixa ({umidade_solo}%) inconsistente com "
                f"solo argiloso e chuva recente ({chuva_72h}mm)"
            )
        
        # Validar coerência com chuva
        if chuva_72h is not None:
            if chuva_72h > 80 and umidade_solo < 40:
                avisos.append(
                    f"Umidade do solo baixa ({umidade_solo}%) após "
                    f"chuva intensa ({chuva_72h}mm)"
                )
        
        return ResultadoValidacao(
            valido=len(erros) == 0,
            erros=erros,
            avisos=avisos
        )
    
    @classmethod
    def validar_dados_completos(cls, dados: Dict) -> ResultadoValidacao:
        """
        Valida um conjunto completo de dados climáticos.
        
        Args:
            dados: Dict com dados climáticos
        
        Returns:
            Resultado consolidado da validação
        """
        erros_totais = []
        avisos_totais = []
        
        # Validar cada campo
        if 'chuva_72h' in dados:
            resultado = cls.validar_chuva_acumulada(dados['chuva_72h'])
            erros_totais.extend(resultado.erros)
            avisos_totais.extend(resultado.avisos)
        
        if 'temperatura' in dados:
            resultado = cls.validar_temperatura(
                dados['temperatura'],
                dados.get('hora_operacao')
            )
            erros_totais.extend(resultado.erros)
            avisos_totais.extend(resultado.avisos)
        
        if 'umidade_solo' in dados:
            resultado = cls.validar_umidade_solo(
                dados['umidade_solo'],
                dados.get('tipo_solo', 'franco'),
                dados.get('chuva_72h')
            )
            erros_totais.extend(resultado.erros)
            avisos_totais.extend(resultado.avisos)
        
        return ResultadoValidacao(
            valido=len(erros_totais) == 0,
            erros=erros_totais,
            avisos=avisos_totais
        )
```

---

## Checklist de Entregas

- [ ] Cliente base de APIs (`apis/base_client.py`)
- [ ] Cliente Open-Meteo (`apis/open_meteo.py`)
- [ ] Simulador IoT realista (`simuladores/iot_sensores.py`)
- [ ] Validadores de clima (`validadores/clima.py`)
- [ ] Validadores de solo e equipamento
- [ ] Sistema de cache configurável
- [ ] Pipeline de normalização
- [ ] Documentação de contrato de dados
- [ ] Testes de integração
- [ ] README da camada de integração

---

## Critérios de Avaliação

1. **Integração com APIs** (30%): Cliente robusto com retry e cache
2. **Simuladores Realistas** (25%): Dados coerentes com física
3. **Validação de Dados** (25%): Consistência e detecção de anomalias
4. **Tratamento de Erros** (15%): Resiliência e fallbacks
5. **Documentação** (5%): Contratos e exemplos de uso

---

Boa sorte! 🚀
