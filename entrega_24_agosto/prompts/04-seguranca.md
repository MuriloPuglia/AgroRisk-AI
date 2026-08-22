# Prompt para Pessoa 4: Segurança da Informação

## Contexto do Projeto

Você está trabalhando no **AgroRisk AI**, um sistema de previsão de risco de atolamento de máquinas agrícolas. O projeto está na Sprint 3, integrando:
- Backend API em Python (FastAPI)
- Banco de dados Oracle com informações operacionais
- Dados sensíveis de operadores, glebas e equipamentos
- Integração com APIs externas

## Sua Responsabilidade: Segurança da Informação

Você é responsável por **implementar a camada de segurança completa** do sistema, incluindo autenticação, autorização, criptografia, auditoria e proteção contra vulnerabilidades comuns.

---

## Objetivos da Sprint 3

1. **Implementar sistema de autenticação** (JWT)
2. **Criar controle de acesso baseado em perfis** (RBAC)
3. **Proteger dados sensíveis** (criptografia em repouso e trânsito)
4. **Implementar sistema de auditoria** (logs de acesso e ações)
5. **Adicionar proteção contra ataques** comuns (SQL Injection, XSS, CSRF)
6. **Configurar HTTPS e segurança de headers**
7. **Criar política de segurança** e documentação

---

## Estrutura de Diretórios a Criar

```
AgroRisk-AI/
├── security/                         # VOCÊ CRIARÁ ESTA PASTA
│   ├── __init__.py
│   ├── auth/                         # Autenticação e autorização
│   │   ├── __init__.py
│   │   ├── jwt_handler.py           # Gerenciamento de tokens JWT
│   │   ├── password.py              # Hash e verificação de senhas
│   │   ├── dependencies.py          # Dependências do FastAPI
│   │   └── middleware.py            # Middlewares de auth
│   ├── rbac/                         # Controle de acesso baseado em roles
│   │   ├── __init__.py
│   │   ├── roles.py                 # Definição de perfis
│   │   ├── permissions.py           # Definição de permissões
│   │   └── decorators.py            # Decoradores de autorização
│   ├── crypto/                       # Criptografia
│   │   ├── __init__.py
│   │   ├── encryption.py            # Criptografia de dados
│   │   └── sensitive_data.py        # Proteção de campos sensíveis
│   ├── audit/                        # Auditoria e logging
│   │   ├── __init__.py
│   │   ├── logger.py                # Logger de auditoria
│   │   ├── middleware.py            # Middleware de logging
│   │   └── models.py                # Modelos de eventos de auditoria
│   ├── validators/                   # Validadores de segurança
│   │   ├── __init__.py
│   │   ├── input_sanitizer.py       # Sanitização de entrada
│   │   └── rate_limiter.py          # Rate limiting
│   └── config/                       # Configurações de segurança
│       ├── __init__.py
│       ├── security_settings.py     # Settings centralizadas
│       └── cors.py                  # Configuração CORS
│
├── sql/
│   └── security/                     # Scripts SQL de segurança
│       ├── create_users_table.sql   # Tabela de usuários
│       ├── create_audit_log.sql     # Tabela de auditoria
│       └── security_views.sql       # Views de segurança
│
└── docs/
    ├── politica_seguranca.md        # Política de segurança
    ├── manual_usuario_seguranca.md  # Manual do usuário
    └── vulnerabilidades.md          # Análise de vulnerabilidades
```

---

## Tarefas Detalhadas

### 1. Sistema de Autenticação JWT

**Arquivo: `security/auth/jwt_handler.py`**

```python
"""
Gerenciamento de tokens JWT para autenticação.
Implementa criação, validação e renovação de tokens.
"""

from datetime import datetime, timedelta
from typing import Dict, Optional
import jwt
from jwt.exceptions import InvalidTokenError

class JWTHandler:
    """Gerenciador de tokens JWT."""
    
    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 30,
        refresh_token_expire_days: int = 7
    ):
        """
        Inicializa o handler JWT.
        
        Args:
            secret_key: Chave secreta para assinar tokens (mín. 32 caracteres)
            algorithm: Algoritmo de assinatura (HS256, RS256, etc)
            access_token_expire_minutes: Tempo de validade do access token
            refresh_token_expire_days: Tempo de validade do refresh token
        """
        if len(secret_key) < 32:
            raise ValueError("Secret key deve ter no mínimo 32 caracteres")
        
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire = timedelta(minutes=access_token_expire_minutes)
        self.refresh_token_expire = timedelta(days=refresh_token_expire_days)
    
    def criar_access_token(
        self,
        dados: Dict,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Cria um access token JWT.
        
        Args:
            dados: Dados a serem incluídos no payload (ex: user_id, role)
            expires_delta: Tempo customizado de expiração (opcional)
        
        Returns:
            Token JWT assinado
        
        Exemplo:
            >>> handler = JWTHandler(secret_key="chave_secreta_minima_32_chars")
            >>> token = handler.criar_access_token({
            ...     "sub": "usuario123",
            ...     "role": "operador",
            ...     "nome": "João Silva"
            ... })
        """
        payload = dados.copy()
        
        # Definir expiração
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + self.access_token_expire
        
        payload.update({
            "exp": expire,
            "iat": datetime.utcnow(),  # Issued at
            "type": "access"
        })
        
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token
    
    def criar_refresh_token(self, user_id: str) -> str:
        """
        Cria um refresh token para renovar access tokens.
        
        Args:
            user_id: ID do usuário
        
        Returns:
            Refresh token JWT
        """
        payload = {
            "sub": user_id,
            "type": "refresh",
            "exp": datetime.utcnow() + self.refresh_token_expire,
            "iat": datetime.utcnow()
        }
        
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token
    
    def validar_token(self, token: str, token_type: str = "access") -> Dict:
        """
        Valida e decodifica um token JWT.
        
        Args:
            token: Token JWT a validar
            token_type: Tipo esperado ("access" ou "refresh")
        
        Returns:
            Payload decodificado do token
        
        Raises:
            InvalidTokenError: Se token for inválido, expirado ou tipo incorreto
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            
            # Verificar tipo do token
            if payload.get("type") != token_type:
                raise InvalidTokenError(
                    f"Tipo de token incorreto. Esperado: {token_type}"
                )
            
            return payload
        
        except jwt.ExpiredSignatureError:
            raise InvalidTokenError("Token expirado")
        
        except jwt.InvalidTokenError as e:
            raise InvalidTokenError(f"Token inválido: {str(e)}")
    
    def renovar_access_token(self, refresh_token: str) -> str:
        """
        Renova um access token usando um refresh token válido.
        
        Args:
            refresh_token: Refresh token válido
        
        Returns:
            Novo access token
        
        Raises:
            InvalidTokenError: Se refresh token for inválido
        """
        payload = self.validar_token(refresh_token, token_type="refresh")
        
        # Criar novo access token com dados do usuário
        # (buscar dados do banco se necessário)
        novo_access_token = self.criar_access_token({
            "sub": payload["sub"]
        })
        
        return novo_access_token


# ─── Arquivo: security/auth/password.py ──────────────────────────────────

"""
Gerenciamento seguro de senhas.
Usa bcrypt para hashing robusto contra rainbow tables e brute-force.
"""

import bcrypt
from typing import Tuple

class PasswordHandler:
    """Gerenciador de hashing e verificação de senhas."""
    
    @staticmethod
    def hash_senha(senha: str) -> str:
        """
        Gera hash seguro de uma senha usando bcrypt.
        
        Args:
            senha: Senha em texto plano
        
        Returns:
            Hash da senha (safe para armazenar no banco)
        
        Exemplo:
            >>> handler = PasswordHandler()
            >>> hash_senha = handler.hash_senha("senha123")
            >>> print(len(hash_senha))
            60
        """
        # Gerar salt e hash em uma operação
        senha_bytes = senha.encode('utf-8')
        salt = bcrypt.gensalt(rounds=12)  # 12 rounds = ~250ms (seguro e rápido)
        hash_senha = bcrypt.hashpw(senha_bytes, salt)
        
        return hash_senha.decode('utf-8')
    
    @staticmethod
    def verificar_senha(senha_texto: str, hash_armazenado: str) -> bool:
        """
        Verifica se uma senha corresponde ao hash armazenado.
        
        Args:
            senha_texto: Senha fornecida pelo usuário
            hash_armazenado: Hash armazenado no banco
        
        Returns:
            True se senha é válida, False caso contrário
        
        Exemplo:
            >>> handler = PasswordHandler()
            >>> hash_senha = handler.hash_senha("senha123")
            >>> handler.verificar_senha("senha123", hash_senha)
            True
            >>> handler.verificar_senha("senhaerrada", hash_senha)
            False
        """
        senha_bytes = senha_texto.encode('utf-8')
        hash_bytes = hash_armazenado.encode('utf-8')
        
        return bcrypt.checkpw(senha_bytes, hash_bytes)
    
    @staticmethod
    def validar_forca_senha(senha: str) -> Tuple[bool, str]:
        """
        Valida força da senha conforme política de segurança.
        
        Requisitos:
        - Mínimo 8 caracteres
        - Pelo menos 1 letra maiúscula
        - Pelo menos 1 letra minúscula
        - Pelo menos 1 número
        - Pelo menos 1 caractere especial
        
        Args:
            senha: Senha a validar
        
        Returns:
            Tupla (válida, mensagem)
        """
        if len(senha) < 8:
            return False, "Senha deve ter no mínimo 8 caracteres"
        
        if not any(c.isupper() for c in senha):
            return False, "Senha deve conter pelo menos 1 letra maiúscula"
        
        if not any(c.islower() for c in senha):
            return False, "Senha deve conter pelo menos 1 letra minúscula"
        
        if not any(c.isdigit() for c in senha):
            return False, "Senha deve conter pelo menos 1 número"
        
        caracteres_especiais = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        if not any(c in caracteres_especiais for c in senha):
            return False, "Senha deve conter pelo menos 1 caractere especial"
        
        return True, "Senha válida"


# ─── Arquivo: security/auth/dependencies.py ──────────────────────────────

"""
Dependências do FastAPI para autenticação e autorização.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict

# Instância do scheme de segurança
security_scheme = HTTPBearer()

# Instância global do JWT handler (será injetada na inicialização da app)
jwt_handler = None  # Será configurado no startup da aplicação

def obter_usuario_atual(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme)
) -> Dict:
    """
    Dependência do FastAPI para extrair usuário atual do token JWT.
    
    Uso:
        @app.get("/protegido")
        async def rota_protegida(usuario: Dict = Depends(obter_usuario_atual)):
            return {"mensagem": f"Olá, {usuario['nome']}"}
    
    Args:
        credentials: Credenciais HTTP Bearer automáticas
    
    Returns:
        Payload do token com dados do usuário
    
    Raises:
        HTTPException 401: Se token for inválido ou ausente
    """
    if jwt_handler is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Sistema de autenticação não configurado"
        )
    
    token = credentials.credentials
    
    try:
        payload = jwt_handler.validar_token(token, token_type="access")
        return payload
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token inválido: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"}
        )

def requer_perfil(*perfis_permitidos: str):
    """
    Decorador/dependência para exigir perfis específicos.
    
    Uso:
        @app.get("/admin")
        async def rota_admin(
            usuario: Dict = Depends(obter_usuario_atual),
            _: None = Depends(requer_perfil("admin", "gestor"))
        ):
            return {"mensagem": "Acesso administrativo"}
    
    Args:
        perfis_permitidos: Lista de perfis que têm acesso
    
    Returns:
        Função de dependência que valida o perfil
    """
    def validar_perfil(usuario: Dict = Depends(obter_usuario_atual)):
        perfil_usuario = usuario.get("role") or usuario.get("perfil")
        
        if perfil_usuario not in perfis_permitidos:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Acesso negado. Perfis permitidos: {', '.join(perfis_permitidos)}"
            )
    
    return validar_perfil
```

---

### 2. Controle de Acesso Baseado em Perfis (RBAC)

**Arquivo: `security/rbac/roles.py`**

```python
"""
Definição de perfis (roles) e suas permissões no sistema.
Implementa RBAC (Role-Based Access Control).
"""

from enum import Enum
from typing import Set, Dict

class Perfil(str, Enum):
    """Perfis de usuário do sistema."""
    ADMIN = "admin"                # Acesso total
    GESTOR = "gestor"              # Gestão de operações e relatórios
    OPERADOR = "operador"          # Operação de campo
    ANALISTA = "analista"          # Análise de dados (seguradora)
    VISITANTE = "visitante"        # Acesso somente leitura

class Permissao(str, Enum):
    """Permissões atômicas do sistema."""
    # Operações
    CRIAR_OPERACAO = "operacao:criar"
    LER_OPERACAO = "operacao:ler"
    ATUALIZAR_OPERACAO = "operacao:atualizar"
    DELETAR_OPERACAO = "operacao:deletar"
    
    # Alertas
    LER_ALERTAS = "alertas:ler"
    GERENCIAR_ALERTAS = "alertas:gerenciar"
    
    # Equipamentos
    GERENCIAR_EQUIPAMENTOS = "equipamentos:gerenciar"
    LER_EQUIPAMENTOS = "equipamentos:ler"
    
    # Relatórios
    GERAR_RELATORIOS = "relatorios:gerar"
    EXPORTAR_DADOS = "relatorios:exportar"
    
    # Usuários
    GERENCIAR_USUARIOS = "usuarios:gerenciar"
    
    # Sistema
    GERENCIAR_SISTEMA = "sistema:gerenciar"
    VER_LOGS_AUDITORIA = "auditoria:ler"

# Mapeamento de perfis para permissões
PERMISSOES_POR_PERFIL: Dict[Perfil, Set[Permissao]] = {
    Perfil.ADMIN: {
        # Admin tem todas as permissões
        *list(Permissao)
    },
    
    Perfil.GESTOR: {
        Permissao.CRIAR_OPERACAO,
        Permissao.LER_OPERACAO,
        Permissao.ATUALIZAR_OPERACAO,
        Permissao.LER_ALERTAS,
        Permissao.GERENCIAR_ALERTAS,
        Permissao.GERENCIAR_EQUIPAMENTOS,
        Permissao.LER_EQUIPAMENTOS,
        Permissao.GERAR_RELATORIOS,
        Permissao.EXPORTAR_DADOS,
    },
    
    Perfil.OPERADOR: {
        Permissao.CRIAR_OPERACAO,
        Permissao.LER_OPERACAO,
        Permissao.LER_ALERTAS,
        Permissao.LER_EQUIPAMENTOS,
    },
    
    Perfil.ANALISTA: {
        Permissao.LER_OPERACAO,
        Permissao.LER_ALERTAS,
        Permissao.GERAR_RELATORIOS,
        Permissao.EXPORTAR_DADOS,
        Permissao.VER_LOGS_AUDITORIA,
    },
    
    Perfil.VISITANTE: {
        Permissao.LER_OPERACAO,
        Permissao.LER_ALERTAS,
    }
}

def usuario_tem_permissao(perfil: Perfil, permissao: Permissao) -> bool:
    """
    Verifica se um perfil possui determinada permissão.
    
    Args:
        perfil: Perfil do usuário
        permissao: Permissão a verificar
    
    Returns:
        True se o perfil possui a permissão
    """
    return permissao in PERMISSOES_POR_PERFIL.get(perfil, set())

def obter_permissoes(perfil: Perfil) -> Set[Permissao]:
    """Retorna todas as permissões de um perfil."""
    return PERMISSOES_POR_PERFIL.get(perfil, set())
```

---

### 3. Sistema de Auditoria

**Arquivo: `security/audit/logger.py`**

```python
"""
Sistema de logging de auditoria.
Registra todas as ações dos usuários para rastreabilidade.
"""

import logging
from datetime import datetime
from typing import Optional, Dict
from enum import Enum
import json

class TipoEvento(str, Enum):
    """Tipos de eventos de auditoria."""
    LOGIN = "login"
    LOGOUT = "logout"
    CRIAR = "criar"
    ATUALIZAR = "atualizar"
    DELETAR = "deletar"
    LER = "ler"
    EXPORTAR = "exportar"
    ACESSO_NEGADO = "acesso_negado"
    ERRO = "erro"

class AuditLogger:
    """Logger especializado para auditoria."""
    
    def __init__(self, log_file: str = "auditoria.log"):
        """
        Inicializa o logger de auditoria.
        
        Args:
            log_file: Arquivo de log
        """
        self.logger = logging.getLogger("auditoria")
        self.logger.setLevel(logging.INFO)
        
        # Handler para arquivo
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # Formato estruturado (JSON-like para parsing)
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
    
    def registrar_evento(
        self,
        tipo_evento: TipoEvento,
        usuario_id: str,
        recurso: str,
        detalhes: Optional[Dict] = None,
        ip_origem: Optional[str] = None,
        sucesso: bool = True
    ) -> None:
        """
        Registra um evento de auditoria.
        
        Args:
            tipo_evento: Tipo do evento
            usuario_id: ID do usuário que executou a ação
            recurso: Recurso acessado (ex: "operacao", "alerta")
            detalhes: Detalhes adicionais (dict)
            ip_origem: IP de origem da requisição
            sucesso: Se a ação foi bem-sucedida
        """
        evento = {
            "timestamp": datetime.utcnow().isoformat(),
            "tipo": tipo_evento.value,
            "usuario_id": usuario_id,
            "recurso": recurso,
            "ip_origem": ip_origem,
            "sucesso": sucesso,
            "detalhes": detalhes or {}
        }
        
        # Log como JSON
        self.logger.info(json.dumps(evento, ensure_ascii=False))
    
    def registrar_login(
        self,
        usuario_id: str,
        ip_origem: str,
        sucesso: bool = True,
        mensagem: Optional[str] = None
    ) -> None:
        """Registra tentativa de login."""
        self.registrar_evento(
            tipo_evento=TipoEvento.LOGIN,
            usuario_id=usuario_id,
            recurso="autenticacao",
            detalhes={"mensagem": mensagem},
            ip_origem=ip_origem,
            sucesso=sucesso
        )
    
    def registrar_acesso_negado(
        self,
        usuario_id: str,
        recurso: str,
        permissao_necessaria: str,
        ip_origem: str
    ) -> None:
        """Registra tentativa de acesso negado."""
        self.registrar_evento(
            tipo_evento=TipoEvento.ACESSO_NEGADO,
            usuario_id=usuario_id,
            recurso=recurso,
            detalhes={"permissao_necessaria": permissao_necessaria},
            ip_origem=ip_origem,
            sucesso=False
        )

# Instância global
audit_logger = AuditLogger()
```

---

### 4. Scripts SQL de Segurança

**Arquivo: `sql/security/create_users_table.sql`**

```sql
-- ========================================================================
-- AgroRisk AI - Tabela de Usuários e Autenticação
-- ========================================================================

-- Tabela de usuários do sistema
CREATE TABLE USUARIOS (
    ID_USUARIO VARCHAR2(50) PRIMARY KEY,
    EMAIL VARCHAR2(255) UNIQUE NOT NULL,
    SENHA_HASH VARCHAR2(255) NOT NULL,  -- Hash bcrypt (60 chars)
    NOME VARCHAR2(200) NOT NULL,
    PERFIL VARCHAR2(20) NOT NULL,       -- admin, gestor, operador, analista, visitante
    ATIVO NUMBER(1) DEFAULT 1,           -- 1 = ativo, 0 = inativo
    DATA_CRIACAO TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    DATA_ULTIMA_ALTERACAO TIMESTAMP,
    ULTIMO_LOGIN TIMESTAMP,
    TENTATIVAS_LOGIN_FALHAS NUMBER DEFAULT 0,
    BLOQUEADO_ATE TIMESTAMP,             -- Bloqueio temporário por tentativas falhas
    CONSTRAINT CHK_PERFIL CHECK (PERFIL IN ('admin', 'gestor', 'operador', 'analista', 'visitante')),
    CONSTRAINT CHK_ATIVO CHECK (ATIVO IN (0, 1))
);

-- Tabela de refresh tokens
CREATE TABLE REFRESH_TOKENS (
    ID_TOKEN VARCHAR2(50) PRIMARY KEY,
    USUARIO_ID VARCHAR2(50) NOT NULL,
    TOKEN_HASH VARCHAR2(255) NOT NULL,   -- Hash do refresh token
    DATA_CRIACAO TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    DATA_EXPIRACAO TIMESTAMP NOT NULL,
    REVOGADO NUMBER(1) DEFAULT 0,        -- 1 = revogado
    IP_ORIGEM VARCHAR2(45),
    USER_AGENT VARCHAR2(500),
    CONSTRAINT FK_REFRESH_USUARIO FOREIGN KEY (USUARIO_ID) REFERENCES USUARIOS(ID_USUARIO) ON DELETE CASCADE
);

-- Índices
CREATE INDEX IDX_USUARIOS_EMAIL ON USUARIOS(EMAIL);
CREATE INDEX IDX_REFRESH_USUARIO ON REFRESH_TOKENS(USUARIO_ID);
CREATE INDEX IDX_REFRESH_EXPIRACAO ON REFRESH_TOKENS(DATA_EXPIRACAO);

-- Inserir usuário admin padrão (senha: Admin@123)
-- Hash bcrypt de "Admin@123" gerado com 12 rounds
INSERT INTO USUARIOS (ID_USUARIO, EMAIL, SENHA_HASH, NOME, PERFIL, ATIVO)
VALUES (
    'USR-ADMIN-001',
    'admin@agrorisk.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5koXEqflg7HNK',  -- Hash de "Admin@123"
    'Administrador Sistema',
    'admin',
    1
);

COMMIT;
```

**Arquivo: `sql/security/create_audit_log.sql`**

```sql
-- ========================================================================
-- AgroRisk AI - Tabela de Log de Auditoria
-- ========================================================================

CREATE TABLE AUDIT_LOG (
    ID_LOG VARCHAR2(50) PRIMARY KEY,
    TIMESTAMP_EVENTO TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    TIPO_EVENTO VARCHAR2(50) NOT NULL,   -- login, logout, criar, atualizar, deletar, etc
    USUARIO_ID VARCHAR2(50),
    RECURSO VARCHAR2(100) NOT NULL,      -- operacao, alerta, usuario, etc
    ACAO VARCHAR2(50),                    -- POST, GET, PUT, DELETE
    IP_ORIGEM VARCHAR2(45),
    USER_AGENT VARCHAR2(500),
    SUCESSO NUMBER(1) DEFAULT 1,          -- 1 = sucesso, 0 = falha
    DETALHES CLOB,                        -- JSON com detalhes adicionais
    CONSTRAINT FK_AUDIT_USUARIO FOREIGN KEY (USUARIO_ID) REFERENCES USUARIOS(ID_USUARIO)
);

-- Índices para consultas rápidas
CREATE INDEX IDX_AUDIT_TIMESTAMP ON AUDIT_LOG(TIMESTAMP_EVENTO DESC);
CREATE INDEX IDX_AUDIT_USUARIO ON AUDIT_LOG(USUARIO_ID);
CREATE INDEX IDX_AUDIT_TIPO ON AUDIT_LOG(TIPO_EVENTO);
CREATE INDEX IDX_AUDIT_RECURSO ON AUDIT_LOG(RECURSO);

-- View para eventos de segurança críticos
CREATE OR REPLACE VIEW VW_EVENTOS_SEGURANCA_CRITICOS AS
SELECT 
    TIMESTAMP_EVENTO,
    TIPO_EVENTO,
    USUARIO_ID,
    RECURSO,
    IP_ORIGEM,
    DETALHES
FROM AUDIT_LOG
WHERE TIPO_EVENTO IN ('acesso_negado', 'login') AND SUCESSO = 0
ORDER BY TIMESTAMP_EVENTO DESC;

COMMIT;
```

---

## Checklist de Entregas

- [ ] Sistema de autenticação JWT completo
- [ ] Gerenciamento seguro de senhas (bcrypt)
- [ ] Controle de acesso RBAC (perfis e permissões)
- [ ] Sistema de auditoria com logging estruturado
- [ ] Tabelas SQL de usuários e auditoria
- [ ] Proteção contra SQL Injection (queries parametrizadas)
- [ ] Rate limiting para APIs
- [ ] Sanitização de inputs
- [ ] Configuração HTTPS e headers de segurança
- [ ] Política de segurança documentada
- [ ] Análise de vulnerabilidades (OWASP Top 10)
- [ ] Manual de uso do sistema de segurança

---

## Critérios de Avaliação

1. **Autenticação e Autorização** (30%): JWT, RBAC, validação
2. **Proteção de Dados** (25%): Criptografia, hashing robusto
3. **Auditoria** (20%): Logs completos e rastreáveis
4. **Proteção contra Ataques** (15%): SQL Injection, XSS, rate limiting
5. **Documentação** (10%): Política de segurança, manuais

---

Boa sorte! 🔒
