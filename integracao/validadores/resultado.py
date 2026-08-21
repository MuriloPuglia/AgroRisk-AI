# -*- coding: utf-8 -*-
"""Resultado padronizado das validações de entrada."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class ResultadoValidacao:
    valido: bool
    erros: List[str] = field(default_factory=list)
    avisos: List[str] = field(default_factory=list)

    def mesclar(self, outro: "ResultadoValidacao") -> "ResultadoValidacao":
        return ResultadoValidacao(
            valido=self.valido and outro.valido,
            erros=self.erros + outro.erros,
            avisos=self.avisos + outro.avisos,
        )

    def para_dict(self) -> Dict[str, Any]:
        return {
            "valido": self.valido,
            "erros": list(self.erros),
            "avisos": list(self.avisos),
        }
