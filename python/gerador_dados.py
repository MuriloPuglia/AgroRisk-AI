import oracledb
import random

connection = oracledb.connect(
    user="####",
    password="####",
    dsn="oracle.fiap.com.br:1521/orcl"
)

print("Conectado ao Oracle com sucesso!")

cursor = connection.cursor()

print("Conectado ao Oracle!")

# LISTAS AUXILIARES

tipos_pneu = [
    "padrao",
    "esteira",
    "alta_flutuacao"
]

equipamentos = [
    "Trator",
    "Colheitadeira",
    "Pulverizador"
]


# GERAÇÃO DOS DADOS


for i in range(200):

    # balanceamento
    tipo_risco = random.choice([
        "BAIXO",
        "MEDIO",
        "ALTO"
    ])

   
    # RISCO ALTO
    

    if tipo_risco == "ALTO":

        chuva = random.randint(80, 100)

        umidade = random.randint(80, 100)

        declividade = random.randint(12, 20)

        distancia = random.randint(10, 80)

        temperatura = random.randint(24, 31)

        solo = "argiloso"

    
    # RISCO MÉDIO
   

    elif tipo_risco == "MEDIO":

        chuva = random.randint(40, 79)

        umidade = random.randint(40, 79)

        declividade = random.randint(5, 11)

        distancia = random.randint(100, 300)

        temperatura = random.randint(25, 33)

        solo = "franco"

   
    # RISCO BAIXO
   

    else:

        chuva = random.randint(0, 39)

        umidade = random.randint(0, 39)

        declividade = random.randint(0, 4)

        distancia = random.randint(400, 1000)

        temperatura = random.randint(26, 36)

        solo = "arenoso"

    # dados auxiliares

    equipamento = random.choice(equipamentos)

    nome_equipamento = f"{equipamento}_{i+1}"

    pneu = random.choice(tipos_pneu)

    
    # INSERT ORACLE
    

    cursor.execute("""
        INSERT INTO sensores_operacao (
            equipamento,
            chuva_72h,
            umidade_solo,
            declividade,
            distancia_agua,
            temperatura,
            tipo_solo,
            tipo_pneu,
            nivel_risco
        )
        VALUES (
            :1, :2, :3, :4,
            :5, :6, :7, :8, :9
        )
    """, (
        nome_equipamento,
        chuva,
        umidade,
        declividade,
        distancia,
        temperatura,
        solo,
        pneu,
        tipo_risco
    ))


# FINALIZAÇÃO


connection.commit()

print("200 registros inseridos com sucesso!")

cursor.close()
connection.close()

print("Conexão encerrada.")
