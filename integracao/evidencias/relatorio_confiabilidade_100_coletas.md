# Relatório de Confiabilidade — 100 Coletas

## Objetivo

Validar a confiabilidade da camada de integração em 100 coletas automatizadas,
garantindo a presença das 11 features do contrato, limites físicos válidos,
timestamp válido e identificação da origem climática.

## Configuração do teste

- Script: `integracao/scripts/teste_confiabilidade_coleta.py`
- Total de coletas: 100
- Coletas com clima simulado: 50
- Coletas com clima real (Open-Meteo): 50
- Features obrigatórias por coleta: 11
- Critério de aprovação: taxa de sucesso >= 99%

## Validações realizadas

Para cada coleta foram verificadas:

1. Presença das 11 features obrigatórias.
2. Validade da operação segundo o validador de entrada.
3. Limites físicos dos valores.
4. Timestamp em formato válido.
5. Presença de `metadata.origem_clima`.
6. Ausência de falhas ou corrupção dos dados.

## Resultado

| Métrica | Resultado |
|---|---:|
| Total de coletas | 100 |
| Coletas simuladas | 50 |
| Coletas com clima real | 50 |
| Coletas aprovadas | 100 |
| Falhas | 0 |
| Taxa de sucesso | 100,00% |
| Meta mínima | 99,00% |

## Conclusão

O teste realizou 100 coletas, sendo 50 com dados simulados e 50 com dados
climáticos reais. Todas as 100 coletas passaram pelas validações previstas,
sem falhas ou corrupção detectada.

A taxa de sucesso obtida foi de **100,00%**, acima da meta mínima de **99%**
definida para a Sprint 4.

## Reprodução

Executar no ambiente virtual do projeto:

```bash
python integracao/scripts/teste_confiabilidade_coleta.py
