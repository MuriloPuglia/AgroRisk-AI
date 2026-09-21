# -*- coding: utf-8 -*-
"""
Sistema de rate limiting para proteção contra brute force.

Responsável por:
- limitar tentativas de login por IP;
- bloquear temporariamente IPs com muitas falhas;
- registrar eventos de rate limit excedido.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone, timedelta
from typing import Dict, List


class RateLimiter:
    """
    Gerencia rate limiting de tentativas de login por IP.
    
    Implementação baseada em arquivo JSON que rastreia
    tentativas de login falhas por IP dentro de uma janela de tempo.
    """
    
    def __init__(
        self,
        arquivo: str = "security/auth/rate_limit.json",
        max_tentativas: int = 5,
        janela_minutos: int = 10,
    ):
        """
        Inicializa o rate limiter.
        
        Args:
            arquivo: Caminho para o arquivo JSON de rate limiting.
            max_tentativas: Número máximo de tentativas permitidas.
            janela_minutos: Janela de tempo em minutos para contar tentativas.
        """
        self.arquivo = arquivo
        self.max_tentativas = max_tentativas
        self.janela_minutos = janela_minutos
        self._tentativas: Dict[str, List[str]] = {}  # ip -> lista de timestamps
        self._carregar()
    
    def _carregar(self) -> None:
        """Carrega os dados de rate limiting do arquivo JSON."""
        if not os.path.exists(self.arquivo):
            self._tentativas = {}
            self._salvar()
            return
        
        try:
            with open(self.arquivo, encoding="utf-8") as fp:
                dados = json.load(fp)
                self._tentativas = dados.get("tentativas_por_ip", {})
        except (json.JSONDecodeError, IOError):
            self._tentativas = {}
    
    def _salvar(self) -> None:
        """Salva os dados de rate limiting no arquivo JSON."""
        os.makedirs(os.path.dirname(self.arquivo), exist_ok=True)
        
        dados = {
            "tentativas_por_ip": self._tentativas,
            "configuracao": {
                "max_tentativas": self.max_tentativas,
                "janela_minutos": self.janela_minutos,
            },
            "atualizado_em": datetime.now(timezone.utc).isoformat(),
        }
        
        with open(self.arquivo, "w", encoding="utf-8") as fp:
            json.dump(dados, fp, indent=2, ensure_ascii=False)
    
    def _limpar_tentativas_antigas(self, ip: str) -> None:
        """
        Remove tentativas fora da janela de tempo.
        
        Args:
            ip: Endereço IP para limpar tentativas antigas.
        """
        if ip not in self._tentativas:
            return
        
        janela_inicio = datetime.now(timezone.utc) - timedelta(minutes=self.janela_minutos)
        tentativas_validas = []
        
        for timestamp_str in self._tentativas[ip]:
            try:
                timestamp = datetime.fromisoformat(timestamp_str)
                if timestamp > janela_inicio:
                    tentativas_validas.append(timestamp_str)
            except (ValueError, TypeError):
                pass
        
        if tentativas_validas:
            self._tentativas[ip] = tentativas_validas
        else:
            del self._tentativas[ip]
        
        self._salvar()
    
    def registrar_tentativa(self, ip: str) -> int:
        """
        Registra uma nova tentativa de login falha para um IP.
        
        Args:
            ip: Endereço IP da tentativa.
            
        Returns:
            Número total de tentativas após o registro.
        """
        self._limpar_tentativas_antigas(ip)
        
        if ip not in self._tentativas:
            self._tentativas[ip] = []
        
        timestamp = datetime.now(timezone.utc).isoformat()
        self._tentativas[ip].append(timestamp)
        self._salvar()
        
        return len(self._tentativas[ip])
    
    def esta_bloqueado(self, ip: str) -> bool:
        """
        Verifica se um IP está bloqueado por exceder o limite.
        
        Args:
            ip: Endereço IP a verificar.
            
        Returns:
            True se o IP está bloqueado, False caso contrário.
        """
        self._limpar_tentativas_antigas(ip)
        
        if ip not in self._tentativas:
            return False
        
        return len(self._tentativas[ip]) >= self.max_tentativas
    
    def tentativas_restantes(self, ip: str) -> int:
        """
        Retorna o número de tentativas restantes para um IP.
        
        Args:
            ip: Endereço IP a verificar.
            
        Returns:
            Número de tentativas restantes antes do bloqueio.
        """
        self._limpar_tentativas_antigas(ip)
        
        if ip not in self._tentativas:
            return self.max_tentativas
        
        return max(0, self.max_tentativas - len(self._tentativas[ip]))
    
    def resetar_tentativas(self, ip: str) -> None:
        """
        Reseta as tentativas de login para um IP (após sucesso).
        
        Args:
            ip: Endereço IP para resetar.
        """
        if ip in self._tentativas:
            del self._tentativas[ip]
            self._salvar()
    
    def tempo_bloqueio_restante(self, ip: str) -> int:
        """
        Retorna o tempo restante de bloqueio em minutos.
        
        Args:
            ip: Endereço IP a verificar.
            
        Returns:
            Minutos restantes de bloqueio, ou 0 se não está bloqueado.
        """
        if not self.esta_bloqueado(ip):
            return 0
        
        # Calcular tempo até a tentativa mais antiga expirar
        if ip not in self._tentativas or not self._tentativas[ip]:
            return 0
        
        try:
            timestamp_mais_antiga = datetime.fromisoformat(self._tentativas[ip][0])
            expiracao = timestamp_mais_antiga + timedelta(minutes=self.janela_minutos)
            restante = expiracao - datetime.now(timezone.utc)
            return max(0, int(restante.total_seconds() / 60))
        except (ValueError, TypeError):
            return 0


# Instância global do rate limiter
rate_limiter = RateLimiter()
