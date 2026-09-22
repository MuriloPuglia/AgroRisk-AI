# -*- coding: utf-8 -*-
"""
Sistema de blacklist para revogação de tokens JWT.

Responsável por:
- manter lista de tokens revogados;
- verificar se token está revogado;
- limpar tokens expirados automaticamente.
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone, timedelta
from typing import Dict, Set


class TokenBlacklist:
    """
    Gerencia blacklist de tokens JWT revogados.
    
    Implementação simples baseada em arquivo JSON que armazena
    tokens revogados com seus timestamps de expiração.
    """
    
    def __init__(self, arquivo: str = "security/auth/blacklist.json"):
        """
        Inicializa a blacklist de tokens.
        
        Args:
            arquivo: Caminho para o arquivo JSON de blacklist.
        """
        self.arquivo = arquivo
        self._blacklist: Dict[str, str] = {}  # hash do token -> expiração_iso
        self._carregar()

    @staticmethod
    def _hash_token(token: str) -> str:
        """Evita persistir o JWT em texto claro."""
        return hashlib.sha256(token.encode("utf-8")).hexdigest()
    
    def _carregar(self) -> None:
        """Carrega a blacklist do arquivo JSON."""
        if not os.path.exists(self.arquivo):
            self._blacklist = {}
            self._salvar()
            return
        
        try:
            with open(self.arquivo, encoding="utf-8") as fp:
                dados = json.load(fp)
                self._blacklist = dados.get("tokens_revogados", {})
        except (json.JSONDecodeError, IOError):
            self._blacklist = {}
    
    def _salvar(self) -> None:
        """Salva a blacklist no arquivo JSON."""
        os.makedirs(os.path.dirname(self.arquivo), exist_ok=True)
        
        dados = {
            "tokens_revogados": self._blacklist,
            "atualizado_em": datetime.now(timezone.utc).isoformat(),
        }
        
        with open(self.arquivo, "w", encoding="utf-8") as fp:
            json.dump(dados, fp, indent=2, ensure_ascii=False)
    
    def revogar_token(self, token: str, expira_em_segundos: int = 3600) -> None:
        """
        Adiciona um token à blacklist.
        
        Args:
            token: Token JWT a revogar.
            expira_em_segundos: Tempo até o token expirar naturalmente (default: 1h).
        """
        expiracao = datetime.now(timezone.utc) + timedelta(seconds=expira_em_segundos)
        self._blacklist[self._hash_token(token)] = expiracao.isoformat()
        self._salvar()
    
    def esta_revogado(self, token: str) -> bool:
        """
        Verifica se um token está na blacklist.
        
        Args:
            token: Token JWT a verificar.
            
        Returns:
            True se o token está revogado, False caso contrário.
        """
        chave = self._hash_token(token)
        if chave not in self._blacklist:
            return False
        
        # Verificar se o token já expirou naturalmente
        expiracao_str = self._blacklist[chave]
        try:
            expiracao = datetime.fromisoformat(expiracao_str)
            if datetime.now(timezone.utc) > expiracao:
                # Token expirado, remover da blacklist
                del self._blacklist[chave]
                self._salvar()
                return False
        except (ValueError, TypeError):
            pass
        
        return True
    
    def limpar_expirados(self) -> int:
        """
        Remove todos os tokens que já expiraram naturalmente.
        
        Returns:
            Número de tokens removidos.
        """
        agora = datetime.now(timezone.utc)
        tokens_para_remover = []
        
        for token, expiracao_str in self._blacklist.items():
            try:
                expiracao = datetime.fromisoformat(expiracao_str)
                if agora > expiracao:
                    tokens_para_remover.append(token)
            except (ValueError, TypeError):
                tokens_para_remover.append(token)
        
        for token in tokens_para_remover:
            del self._blacklist[token]
        
        if tokens_para_remover:
            self._salvar()
        
        return len(tokens_para_remover)
    
    def total_revogados(self) -> int:
        """
        Retorna o número total de tokens na blacklist.
        
        Returns:
            Quantidade de tokens revogados.
        """
        return len(self._blacklist)


# Instância global da blacklist
token_blacklist = TokenBlacklist()
