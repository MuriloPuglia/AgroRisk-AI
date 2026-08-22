# Queries de Uso Comum — AgroRisk AI

## 1. Objetivo

Este documento reúne consultas SQL de uso recorrente na camada de dados do AgroRisk AI.

As queries podem ser utilizadas para:

- consultas operacionais;
- apoio ao Backend;
- geração de indicadores;
- alimentação do Dashboard;
- validação dos dados;
- auditoria;
- análise histórica.

---

## 2. Consultar Operações Recentes

Exibe as operações mais recentes registradas em `SENSORES_OPERACAO`.

```sql
SELECT
    id,
    equipamento,
    chuva_72h,
    umidade_solo,
    declividade,
    distancia_agua,
    temperatura,
    tipo_solo,
    tipo_pneu,
    nivel_risco,
    data_coleta
FROM sensores_operacao
ORDER BY data_coleta DESC;
```

---

## 3. Consultar uma Operação pelo ID

Permite localizar uma operação específica.

```sql
SELECT *
FROM sensores_operacao
WHERE id = :id_operacao;
```

O parâmetro `:id_operacao` deve receber o identificador da operação desejada.

---

## 4. Consultar Resultados de Risco

Exibe os scores e classificações armazenados.

```sql
SELECT
    id,
    equipamento,
    score_risco,
    classificacao,
    recomendacao,
    data_analise,
    id_operacao
FROM risco_operacional
ORDER BY data_analise DESC;
```

---

## 5. Consultar Risco de uma Operação Específica

Utiliza `ID_OPERACAO` para localizar o resultado relacionado a uma operação.

```sql
SELECT
    id,
    equipamento,
    score_risco,
    classificacao,
    recomendacao,
    data_analise
FROM risco_operacional
WHERE id_operacao = :id_operacao
ORDER BY data_analise DESC;
```

---

## 6. Consultar Alertas de uma Operação

```sql
SELECT
    id,
    equipamento,
    nivel_alerta,
    mensagem,
    data_alerta
FROM alertas
WHERE id_operacao = :id_operacao
ORDER BY data_alerta DESC;
```

---

## 7. Indicadores Gerais de Risco

Retorna indicadores gerais que podem ser utilizados em cards do Dashboard.

```sql
SELECT
    COUNT(*) AS total_analises,
    ROUND(AVG(score_risco), 2) AS score_medio,
    MIN(score_risco) AS menor_score,
    MAX(score_risco) AS maior_score,
    SUM(
        CASE
            WHEN classificacao = 'ALTO' THEN 1
            ELSE 0
        END
    ) AS total_alto_risco
FROM risco_operacional;
```

---

## 8. Distribuição por Classificação

Mostra quantas análises existem em cada nível de risco.

```sql
SELECT
    classificacao,
    COUNT(*) AS total,
    ROUND(AVG(score_risco), 2) AS score_medio
FROM risco_operacional
GROUP BY classificacao
ORDER BY
    CASE classificacao
        WHEN 'ALTO' THEN 1
        WHEN 'MEDIO' THEN 2
        WHEN 'BAIXO' THEN 3
        ELSE 4
    END;
```

---

## 9. Equipamentos com Maior Risco

Utiliza a view `VW_RISCO_EQUIPAMENTOS`.

```sql
SELECT
    equipamento,
    total_analises,
    total_alto,
    total_medio,
    total_baixo,
    score_medio,
    maior_score
FROM vw_risco_equipamentos
ORDER BY score_medio DESC;
```

Essa consulta pode ser utilizada para criar rankings de equipamentos no Dashboard.

---

## 10. Último Risco de Cada Equipamento

Utiliza a view `VW_ULTIMO_RISCO_EQUIPAMENTO`.

```sql
SELECT
    equipamento,
    score_risco,
    classificacao,
    recomendacao,
    data_analise
FROM vw_ultimo_risco_equipamento
ORDER BY score_risco DESC;
```

---

## 11. Consultar Alertas Críticos

Utiliza a view `VW_ALERTAS_CRITICOS`.

```sql
SELECT
    equipamento,
    nivel_alerta,
    mensagem,
    data_alerta
FROM vw_alertas_criticos
ORDER BY data_alerta DESC;
```

---

## 12. Total de Alertas por Nível

```sql
SELECT
    nivel_alerta,
    COUNT(*) AS total_alertas
FROM alertas
GROUP BY nivel_alerta
ORDER BY total_alertas DESC;
```

---

## 13. Últimas 10 Análises

Consulta útil para tabelas de histórico recente no Dashboard.

```sql
SELECT *
FROM (
    SELECT
        id,
        equipamento,
        score_risco,
        classificacao,
        recomendacao,
        data_analise,
        id_operacao
    FROM risco_operacional
    ORDER BY data_analise DESC, id DESC
)
WHERE ROWNUM <= 10;
```

---

## 14. Consultar Somente Análises de Alto Risco

```sql
SELECT
    equipamento,
    score_risco,
    classificacao,
    recomendacao,
    data_analise,
    id_operacao
FROM risco_operacional
WHERE classificacao = 'ALTO'
ORDER BY score_risco DESC, data_analise DESC;
```

---

## 15. Médias Gerais dos Sensores

```sql
SELECT
    ROUND(AVG(chuva_72h), 2) AS chuva_media,
    ROUND(AVG(umidade_solo), 2) AS umidade_media,
    ROUND(AVG(declividade), 2) AS declividade_media,
    ROUND(AVG(distancia_agua), 2) AS distancia_media_agua,
    ROUND(AVG(temperatura), 2) AS temperatura_media
FROM sensores_operacao;
```

---

## 16. Resumo de Sensores por Equipamento

Utiliza a view `VW_RESUMO_SENSORES`.

```sql
SELECT *
FROM vw_resumo_sensores
ORDER BY equipamento;
```

Essa consulta fornece informações consolidadas como:

- quantidade de coletas;
- chuva média;
- umidade média;
- declividade média;
- distância média da água;
- temperatura média;
- primeira coleta;
- última coleta.

---

## 17. Relacionar Operação e Resultado de Risco

Consulta utilizando a Foreign Key `ID_OPERACAO`.

```sql
SELECT
    s.id AS id_operacao,
    s.equipamento,
    s.chuva_72h,
    s.umidade_solo,
    s.declividade,
    s.distancia_agua,
    s.temperatura,
    r.score_risco,
    r.classificacao,
    r.recomendacao,
    r.data_analise
FROM sensores_operacao s
JOIN risco_operacional r
    ON r.id_operacao = s.id
ORDER BY r.data_analise DESC;
```

Essa consulta demonstra a rastreabilidade entre os dados de entrada e o resultado calculado posteriormente.

---

## 18. Relacionar Operação e Alerta

```sql
SELECT
    s.id AS id_operacao,
    s.equipamento,
    s.umidade_solo,
    s.chuva_72h,
    a.nivel_alerta,
    a.mensagem,
    a.data_alerta
FROM sensores_operacao s
JOIN alertas a
    ON a.id_operacao = s.id
ORDER BY a.data_alerta DESC;
```

---

## 19. Consultar Fluxo Completo de uma Operação

Permite visualizar os dados da operação, o risco e o alerta associados ao mesmo `ID_OPERACAO`.

```sql
SELECT
    s.id AS id_operacao,
    s.equipamento,
    s.chuva_72h,
    s.umidade_solo,
    s.declividade,
    s.distancia_agua,
    s.temperatura,
    s.tipo_solo,
    s.tipo_pneu,
    r.score_risco,
    r.classificacao,
    r.recomendacao,
    a.nivel_alerta,
    a.mensagem
FROM sensores_operacao s
LEFT JOIN risco_operacional r
    ON r.id_operacao = s.id
LEFT JOIN alertas a
    ON a.id_operacao = s.id
WHERE s.id = :id_operacao;
```

Essa query pode ser utilizada para demonstrar o fluxo:

```text
Operação
   |
   +---- Score de Risco
   |
   +---- Alerta
```

---

## 20. Verificar Registros de Risco Legados

Registros antigos podem não possuir `ID_OPERACAO`.

```sql
SELECT
    id,
    equipamento,
    score_risco,
    classificacao,
    data_analise
FROM risco_operacional
WHERE id_operacao IS NULL;
```

Esses registros são mantidos para preservação do histórico.

---

## 21. Verificar Alertas Legados

```sql
SELECT
    id,
    equipamento,
    nivel_alerta,
    mensagem,
    data_alerta
FROM alertas
WHERE id_operacao IS NULL;
```

---

## 22. Verificar Riscos Órfãos

Verifica se existe algum registro de risco apontando para uma operação inexistente.

```sql
SELECT
    r.id,
    r.id_operacao,
    r.equipamento
FROM risco_operacional r
WHERE r.id_operacao IS NOT NULL
  AND NOT EXISTS (
      SELECT 1
      FROM sensores_operacao s
      WHERE s.id = r.id_operacao
  );
```

O resultado esperado é nenhuma linha.

---

## 23. Verificar Alertas Órfãos

```sql
SELECT
    a.id,
    a.id_operacao,
    a.equipamento
FROM alertas a
WHERE a.id_operacao IS NOT NULL
  AND NOT EXISTS (
      SELECT 1
      FROM sensores_operacao s
      WHERE s.id = a.id_operacao
  );
```

O resultado esperado é nenhuma linha.

---

## 24. Verificar Dados de Sensores Inválidos

```sql
SELECT COUNT(*) AS sensores_invalidos
FROM sensores_operacao
WHERE chuva_72h < 0
   OR umidade_solo < 0
   OR umidade_solo > 100
   OR declividade < 0
   OR distancia_agua < 0
   OR temperatura < -50
   OR temperatura > 60
   OR (
        nivel_risco IS NOT NULL
        AND nivel_risco NOT IN ('BAIXO', 'MEDIO', 'ALTO')
   );
```

O resultado esperado é:

```text
0
```

---

## 25. Verificar Scores Inválidos

```sql
SELECT COUNT(*) AS riscos_invalidos
FROM risco_operacional
WHERE score_risco < 0
   OR score_risco > 100
   OR classificacao NOT IN (
       'BAIXO',
       'MEDIO',
       'ALTO'
   );
```

---

## 26. Verificar Alertas Inválidos

```sql
SELECT COUNT(*) AS alertas_invalidos
FROM alertas
WHERE nivel_alerta NOT IN (
    'BAIXO',
    'MODERADO',
    'CRITICO'
);
```

---

## 27. Verificar Objetos do Banco

Consulta utilizada para conferir Procedures, Functions e Views.

```sql
SELECT
    object_name,
    object_type,
    status
FROM user_objects
WHERE (
       object_name LIKE 'SP_%'
    OR object_name LIKE 'FN_%'
    OR object_name LIKE 'VW_%'
)
ORDER BY object_type, object_name;
```

Os objetos implementados devem aparecer com:

```text
STATUS = VALID
```

---

## 28. Verificar Foreign Keys

```sql
SELECT
    constraint_name,
    table_name,
    constraint_type,
    status
FROM user_constraints
WHERE constraint_name IN (
    'FK_RISCO_OPERACAO',
    'FK_ALERTA_OPERACAO'
)
ORDER BY constraint_name;
```

O resultado esperado é:

```text
FK_ALERTA_OPERACAO    ALERTAS              R    ENABLED
FK_RISCO_OPERACAO     RISCO_OPERACIONAL    R    ENABLED
```

---

## 29. Utilização pelo Dashboard

As consultas analíticas podem ser utilizadas pela camada de visualização para gerar:

- cards de indicadores;
- ranking de equipamentos;
- tabelas de histórico;
- distribuição dos níveis de risco;
- alertas críticos;
- médias dos sensores;
- acompanhamento das análises recentes.

Para simplificar o acesso, o Dashboard também pode consultar diretamente as views criadas na camada de dados.

Principais views disponíveis:

```text
VW_ALERTAS_CRITICOS
VW_DASHBOARD_RISCO
VW_RESUMO_SENSORES
VW_RISCO_EQUIPAMENTOS
VW_ULTIMO_RISCO_EQUIPAMENTO
```

---

## 30. Considerações Finais

As queries apresentadas neste documento fornecem suporte às principais operações de consulta, validação, auditoria e análise do AgroRisk AI.

A utilização de consultas padronizadas e views permite reduzir duplicação de lógica entre as diferentes camadas do sistema e facilita a integração entre banco de dados, Backend e Dashboard.
