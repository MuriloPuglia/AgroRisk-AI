# -*- coding: utf-8 -*-
"""
Testes de segurança do AgroRisk AI.

Testa:
- Autenticação (senha errada, usuário inativo, token expirado)
- RBAC (verificar 403 em perfis sem permissão)
- Auditoria (confirmar que login e previsão geram registros)
- Rate limiting (proteção contra brute force)
"""

from __future__ import annotations

import os
import sys
import unittest
from datetime import datetime, timezone, timedelta

# Adicionar raiz do projeto ao path
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from fastapi.testclient import TestClient
from fastapi import HTTPException

from backend.main import app
from security.auth.user_repository import user_repository
from security.auth.auth_service import AuthService
from security.auth.schemas import LoginRequest
from security.auth.jwt_handler import JWTHandler
from security.auth.token_blacklist import token_blacklist
from security.auth.rate_limiter import rate_limiter
from security.rbac.roles import Perfil, Permissao, usuario_tem_permissao
from security.audit.logger import audit_logger, TipoEvento
from backend.config import settings


PAYLOAD_RISCO = {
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
    "fonte_dados": "MANUAL",
}


class TestAutenticacao(unittest.TestCase):
    """Testes de autenticação de usuários."""
    
    def setUp(self):
        """Configuração inicial dos testes."""
        self.client = TestClient(app)
        self.auth_service = AuthService()

        # Limpar estado do rate limiter entre os testes
        rate_limiter.resetar_tentativas("testclient")
    
    def test_login_senha_errada(self):
        """Testa login com senha incorreta."""
        response = self.client.post(
            "/api/v1/auth/login",
            json={"login": "admin", "senha": "SenhaErrada123#"}
        )
        
        self.assertEqual(response.status_code, 401)
        self.assertIn("detail", response.json())
    
    def test_login_usuario_inativo(self):
        """Testa login com usuário inativo."""
        # Criar usuário inativo
        try:
            user_repository.criar_usuario(
                login="inativo_test",
                senha="Test123#",
                nome="Usuário Inativo",
                email="inativo@test.com",
                role="visitante",
                ativo=False,
            )
        except ValueError:
            # Usuário já existe, atualizar para inativo
            user_repository.atualizar_usuario("inativo_test", ativo=False)
        
        response = self.client.post(
            "/api/v1/auth/login",
            json={"login": "inativo_test", "senha": "Test123#"}
        )
        
        self.assertEqual(response.status_code, 403)
        self.assertIn("detail", response.json())
    
    def test_token_expirado(self):
        """Testa validação de token expirado."""
        # Criar token já expirado (simular com timestamp antigo)
        jwt_handler = JWTHandler(secret_key=settings.jwt_secret_key)
        
        # Token com expiração no passado
        token = jwt_handler.criar_access_token(
            {"sub": "test_user", "role": "admin"},
            expires_delta=timedelta(seconds=-1)
        )
        
        # Tentar acessar endpoint protegido
        response = self.client.post(
            "/risco",
            json=PAYLOAD_RISCO,
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Deve retornar 401 ou 422 (token inválido)
        self.assertIn(response.status_code, [401, 422])


class TestRBAC(unittest.TestCase):
    """Testes de Role-Based Access Control."""

    def test_reconhecer_alerta_e_permissao_exclusiva_do_gestor(self):
        for perfil in Perfil:
            with self.subTest(perfil=perfil.value):
                esperado = perfil == Perfil.GESTOR
                self.assertEqual(
                    usuario_tem_permissao(perfil, Permissao.RECONHECER_ALERTA),
                    esperado,
                )
    
    def setUp(self):
        """Configuração inicial dos testes."""
        self.client = TestClient(app)
        self.auth_service = AuthService()

        # Limpar estado do rate limiter entre os testes
        rate_limiter.resetar_tentativas("testclient")
    
    def _obter_token(self, login: str, senha: str) -> str:
        """Obtém token JWT para um usuário."""
        response = self.client.post(
            "/api/v1/auth/login",
            json={"login": login, "senha": senha}
        )
        
        if response.status_code == 200:
            return response.json()["access_token"]
        
        raise ValueError(f"Falha ao obter token: {response.json()}")
    
    def test_visitante_sem_previsao(self):
        """Testa que Visitante não pode executar previsão."""
        # Fazer login como visitante
        token = self._obter_token("visitante", "Visitante123#")
        
        # Tentar executar previsão com payload correto (OperacaoAgricolaRequest)
        response = self.client.post(
            "/risco",
            json=PAYLOAD_RISCO,
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Deve retornar 403 Forbidden
        self.assertEqual(response.status_code, 403)
    
    def test_operador_tem_previsao(self):
        """Testa que Operador pode executar previsão."""
        # Fazer login como operador
        token = self._obter_token("operador", "Operador123#")
        
        # Executar previsão com payload correto (OperacaoAgricolaRequest)
        response = self.client.post(
            "/risco",
            json=PAYLOAD_RISCO,
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Deve retornar 200 OK
        self.assertEqual(response.status_code, 200)
    
    def test_gestor_sem_logs(self):
        """Testa que Gestor não pode consultar logs de auditoria."""
        # Fazer login como gestor
        token = self._obter_token("gestor", "Gestor123#")
        
        # Tentar consultar logs
        response = self.client.get(
            "/api/v1/auditoria/logs",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Deve retornar 403 Forbidden
        self.assertEqual(response.status_code, 403)
    
    def test_admin_tem_logs(self):
        """Testa que Admin pode consultar logs de auditoria."""
        # Fazer login como admin
        token = self._obter_token("admin", "Admin123#")
        
        # Consultar logs
        response = self.client.get(
            "/api/v1/auditoria/logs",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Deve retornar 200 OK
        self.assertEqual(response.status_code, 200)


class TestAuditoria(unittest.TestCase):
    """Testes de registro de auditoria."""
    
    def setUp(self):
        """Configuração inicial dos testes."""
        self.client = TestClient(app)
        rate_limiter.resetar_tentativas("testclient")
    
    def test_login_gera_log(self):
        """Testa que login bem-sucedido gera registro em auditoria."""
        # Fazer login
        response = self.client.post(
            "/api/v1/auth/login",
            json={"login": "admin", "senha": "Admin123#"}
        )
        
        self.assertEqual(response.status_code, 200)
        
        # Verificar se log foi registrado
        from security.audit.log_query import log_query_service
        
        # Consultar logs recentes
        resultado = log_query_service.consultar(
            tipo_evento="login",
            page=1,
            page_size=5,
        )
        
        # Deve ter pelo menos 1 log de login
        self.assertGreater(resultado["total"], 0)
    
    def test_previsao_gera_log(self):
        """Testa que previsão gera registro em auditoria."""
        # Fazer login
        login_response = self.client.post(
            "/api/v1/auth/login",
            json={"login": "admin", "senha": "Admin123#"}
        )
        
        token = login_response.json()["access_token"]
        
        # Executar previsão com payload correto (OperacaoAgricolaRequest)
        self.client.post(
            "/risco",
            json=PAYLOAD_RISCO,
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Verificar se log foi registrado
        from security.audit.log_query import log_query_service
        
        # Consultar logs de previsão
        resultado = log_query_service.consultar(
            tipo_evento="previsao_executada",
            page=1,
            page_size=5,
        )
        
        # Deve ter pelo menos 1 log de previsão
        self.assertGreater(resultado["total"], 0)


class TestRateLimit(unittest.TestCase):
    """Testes de rate limiting."""
    
    def setUp(self):
        """Configuração inicial dos testes."""
        self.client = TestClient(app)
    
    def test_rate_limit_brute_force(self):
        """Testa que rate limit bloqueia após muitas tentativas."""
        ip_teste = "testclient"
        
        # Resetar rate limiter
        rate_limiter.resetar_tentativas(ip_teste)
        
        # Fazer 5 tentativas falhas
        for i in range(5):
            response = self.client.post(
                "/api/v1/auth/login",
                json={"login": "admin", "senha": f"SenhaErrada{i}#"}
            )
            
            # Deve retornar 401 (não bloqueado ainda)
            self.assertEqual(response.status_code, 401)
        
        # 6ª tentativa deve ser bloqueada
        response = self.client.post(
            "/api/v1/auth/login",
            json={"login": "admin", "senha": "SenhaErrada6#"}
        )
        
        # Deve retornar 429 Too Many Requests
        self.assertEqual(response.status_code, 429)
        
        # Limpar após teste
        rate_limiter.resetar_tentativas(ip_teste)


class TestMascaramento(unittest.TestCase):
    """Testes de mascaramento de dados sensíveis."""
    
    def test_mascarar_senha(self):
        """Testa que senhas são completamente mascaradas."""
        from security.crypto.sensitive_data import mascarar_valor
        
        resultado = mascarar_valor("senha", "MinhaSenha123#")
        
        # Deve retornar apenas ***
        self.assertEqual(resultado, "***")
    
    def test_mascarar_token_jwt(self):
        """Testa que tokens JWT são parcialmente mascarados."""
        from security.crypto.sensitive_data import mascarar_valor
        
        token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
        
        resultado = mascarar_valor("access_token", token)
        
        # Deve conter primeiros 6 caracteres e últimos 4
        self.assertTrue(resultado.startswith("eyJhbG"))
        self.assertTrue(resultado.endswith("w5c"))
        self.assertIn("...", resultado)
    
    def test_mascarar_email(self):
        """Testa que emails são parcialmente mascarados."""
        from security.crypto.sensitive_data import mascarar_valor
        
        resultado = mascarar_valor("email", "rodnei.reis@agrorisk.local")
        
        # Deve mascarar parte antes do @
        self.assertIn("@", resultado)
        self.assertIn("***", resultado)


class TestTokenBlacklist(unittest.TestCase):
    """Testes de blacklist de tokens."""
    
    def test_revogar_token(self):
        """Testa que token pode ser revogado."""
        # Criar token de teste
        jwt_handler = JWTHandler(secret_key=settings.jwt_secret_key)
        token = jwt_handler.criar_access_token({"sub": "test", "role": "admin"})
        
        # Verificar que não está na blacklist
        self.assertFalse(token_blacklist.esta_revogado(token))
        
        # Revogar token
        token_blacklist.revogar_token(token)
        
        # Verificar que agora está na blacklist
        self.assertTrue(token_blacklist.esta_revogado(token))


if __name__ == "__main__":
    unittest.main()
