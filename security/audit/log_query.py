# -*- coding: utf-8 -*-
"""
Serviço de consulta de logs de auditoria.

Responsável por:
- ler arquivo de logs;
- parsear logs JSON;
- filtrar por período/tipo/usuário;
- paginar resultados.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class LogQueryService:
    """Gerencia consultas ao arquivo de logs de auditoria."""
    
    def __init__(self, arquivo: str = "auditoria.log"):
        """
        Inicializa o serviço de consulta.
        
        Args:
            arquivo: Caminho para o arquivo de logs.
        """
        self.arquivo = arquivo

    @staticmethod
    def _parsear_linha(linha: str) -> Optional[Dict[str, Any]]:
        """Aceita JSON puro ou o formato antigo `data | LEVEL | {json}`."""
        candidatos = [linha]
        if " | " in linha:
            candidatos.append(linha.rsplit(" | ", 1)[-1])

        for candidato in candidatos:
            try:
                entrada = json.loads(candidato)
            except json.JSONDecodeError:
                continue
            if isinstance(entrada, dict):
                return entrada
        return None
    
    def _ler_logs(self) -> List[Dict[str, Any]]:
        """
        Lê o arquivo de logs e parseia todas as entradas JSON.
        
        Returns:
            Lista de dicionários com os logs parseados.
        """
        if not os.path.exists(self.arquivo):
            return []
        
        logs = []
        
        try:
            with open(self.arquivo, encoding="utf-8") as fp:
                for linha in fp:
                    linha = linha.strip()
                    if not linha:
                        continue
                    
                    log_entry = self._parsear_linha(linha)
                    if log_entry is not None:
                        logs.append(log_entry)
        except IOError:
            return []
        
        return logs
    
    def consultar(
        self,
        page: int = 1,
        page_size: int = 50,
        tipo_evento: Optional[str] = None,
        usuario_id: Optional[str] = None,
        data_inicio: Optional[datetime] = None,
        data_fim: Optional[datetime] = None,
        sucesso: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Consulta logs com filtros e paginação.
        
        Args:
            page: Número da página (começa em 1).
            page_size: Tamanho da página.
            tipo_evento: Filtrar por tipo de evento.
            usuario_id: Filtrar por ID do usuário.
            data_inicio: Filtrar a partir desta data.
            data_fim: Filtrar até esta data.
            sucesso: Filtrar por sucesso/falha.
            
        Returns:
            Dicionário com logs, total, página e metadados.
        """
        logs = self._ler_logs()
        
        # Aplicar filtros
        logs_filtrados = []
        
        for log in logs:
            # Filtro por tipo de evento
            if tipo_evento and log.get("tipo_evento") != tipo_evento:
                continue
            
            # Filtro por usuário
            if usuario_id and log.get("usuario_id") != usuario_id:
                continue
            
            # Filtro por sucesso
            if sucesso is not None and log.get("sucesso") != sucesso:
                continue
            
            # Filtro por período
            if data_inicio or data_fim:
                try:
                    timestamp_str = log.get("timestamp")
                    if not timestamp_str:
                        continue
                    
                    timestamp = datetime.fromisoformat(timestamp_str)
                    
                    if data_inicio and timestamp < data_inicio:
                        continue
                    
                    if data_fim and timestamp > data_fim:
                        continue
                except (ValueError, TypeError):
                    continue
            
            logs_filtrados.append(log)
        
        # Ordenar por timestamp (mais recente primeiro)
        logs_filtrados.sort(
            key=lambda x: x.get("timestamp", ""),
            reverse=True,
        )
        
        # Paginar
        total = len(logs_filtrados)
        inicio = (page - 1) * page_size
        fim = inicio + page_size
        logs_pagina = logs_filtrados[inicio:fim]
        
        return {
            "logs": logs_pagina,
            "total": total,
            "pagina": page,
            "tamanho_pagina": page_size,
            "total_paginas": (total + page_size - 1) // page_size if total > 0 else 0,
            "filtros_aplicados": {
                "tipo_evento": tipo_evento,
                "usuario_id": usuario_id,
                "data_inicio": data_inicio.isoformat() if data_inicio else None,
                "data_fim": data_fim.isoformat() if data_fim else None,
                "sucesso": sucesso,
            },
        }
    
    def estatisticas(self) -> Dict[str, Any]:
        """
        Retorna estatísticas gerais dos logs.
        
        Returns:
            Dicionário com estatísticas de eventos.
        """
        logs = self._ler_logs()
        
        # Contar por tipo de evento
        contagem_tipos = {}
        contagem_sucesso = {"sucesso": 0, "falha": 0}
        contagem_usuarios = {}
        
        for log in logs:
            # Por tipo
            tipo = log.get("tipo_evento", "desconhecido")
            contagem_tipos[tipo] = contagem_tipos.get(tipo, 0) + 1
            
            # Por sucesso
            if log.get("sucesso"):
                contagem_sucesso["sucesso"] += 1
            else:
                contagem_sucesso["falha"] += 1
            
            # Por usuário
            usuario = log.get("usuario_id")
            if usuario:
                contagem_usuarios[usuario] = contagem_usuarios.get(usuario, 0) + 1
        
        return {
            "total_eventos": len(logs),
            "por_tipo": contagem_tipos,
            "por_resultado": contagem_sucesso,
            "usuarios_ativos": len(contagem_usuarios),
            "top_usuarios": sorted(
                contagem_usuarios.items(),
                key=lambda x: x[1],
                reverse=True,
            )[:10],
        }


# Instância global do serviço de consulta
log_query_service = LogQueryService()
