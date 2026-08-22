Introdução
1)   CHALLENGE SOMPO

Olá, turma! Chegamos à terceira entrega do desafio em parceria com a Sompo Seguros. Nas Sprints anteriores, vocês estruturaram a base de dados, conectaram as fontes de telemetria e desenvolveram os primeiros modelos preditivos capazes de gerar um score de risco. Agora, o foco muda do “o que” para o “como funciona junto”: é hora de integrar esses componentes em um sistema único e funcional.

Esta Sprint é sobre integração. Um modelo preditivo isolado não muda a operação de campo; ele só gera valor quando recebe dados reais, processa em tempo hábil e entrega o resultado de forma compreensível ao operador, ao gestor de frota ou ao analista da seguradora. O desafio agora é fazer os módulos conversarem: a entrada de dados, o banco, o modelo de risco e a saída para o usuário precisam formar um fluxo contínuo e estável.

A meta desta etapa é entregar um MVP com cerca de 60% da solução prometida em funcionamento. Não se espera um produto final polido, mas um protótipo que demonstre o caminho completo de ponta a ponta: os dados entram, são armazenados e processados, o modelo gera o score de risco e o sistema apresenta esse resultado em uma interface simples. A robustez e a clareza dessa integração são mais importantes, neste momento, do que a sofisticação visual.

Mantenham o rigor técnico e a visão sistêmica. Cada conexão entre módulos, cada query estruturada e cada cuidado com a segurança dos dados aproximam o grupo de uma solução que realmente apoia a Sompo a transformar a gestão de risco de reativa em preventiva, reduzindo sinistros nas operações e no transporte de equipamentos.

 

2)   CONTEXTO

Nesta fase, o objetivo é transformar os componentes desenvolvidos nas Sprints anteriores em uma solução funcional integrada. O foco central é a construção do sistema que conecta a entrada de dados ao modelo de risco e à saída para o usuário, usando exclusivamente as disciplinas do primeiro ano. O backend, desenvolvido em Python, assume o papel de orquestrar o fluxo: recebe os dados ambientais e operacionais, persiste as informações no banco, aciona o modelo preditivo treinado na Sprint anterior e disponibiliza o score de risco e os alertas resultantes.

A continuidade do projeto se dá pela integração das fontes de dados e pela camada de apresentação. O sistema deve receber dados de telemetria, ambiente e operação, simulados ou reais, organizá-los no banco e processá-los de forma rastreável, garantindo a segurança e a integridade das informações. A saída é apresentada em uma interface simples, como um dashboard básico que exibe os scores de risco e os alertas por equipamento, operação ou região, mantendo a clareza necessária para a tomada de decisão preventiva.

Vale ressaltar que a sua solução será pública em todas as etapas, isto é, a empresa poderá incorporar parte ou integralmente a sua ideia em sua prateleira de produtos. Academicamente, a FIAP recomenda que, se o grupo pretende ir além dessa simulação de atendimento de clientes reais por meio do programa Challenge Sprint, a ideia seja mantida em sigilo e que o grupo manifeste na primeira capa que não deseja concorrer ao prêmio de melhor projeto Sompo. Neste caso, a solução será mantida em sigilo pela equipe de tutores, que corrigirá a solução e atribuirá os devidos pontos sem compartilhar qualquer informação com a empresa.

Por outro lado, é importante considerar que os melhores projetos serão premiados, já que existe o pódio de primeiro, segundo e terceiro colocados no Festival NEXT. Esses projetos poderão ganhar visibilidade em seus portfólios pessoais perante esta e outras empresas enquanto alunos desenvolvedores em formação na FIAP.

 

3)   OBJETIVOS

Os objetivos desta Sprint foram definidos para consolidar um protótipo funcional integrado, com cerca de 60% da solução em funcionamento, atendendo às User Stories selecionadas. Os principais objetivos são:

Backend integrador: desenvolver, em Python, o backend que organiza o fluxo de dados e conecta a entrada de informações ao modelo de risco desenvolvido na Sprint 2.
Engenharia de dados: consolidar o banco de dados (relacional ou não relacional), persistindo os dados recebidos e os scores gerados, com pipelines prontos para alimentar o modelo.
Integração com fontes: receber dados de telemetria, ambiente e operação, por simulação ou por dispositivos reais, validando como esses dados chegam e alimentam o sistema.
Segurança da informação: aplicar controle de acesso, proteção das APIs ou serviços e integridade dos dados, evitando vulnerabilidades comuns na integração entre sistemas.
Interface simples: apresentar os resultados em uma interface simples (dashboard básico ou relatório), exibindo os scores de risco e os alertas de forma clara, sem desenvolver front-end sofisticado.
 

4)   REQUISITOS TÉCNICOS E FUNCIONAIS

A proposta técnica deve demonstrar coerência na construção da solução, considerando:

Backend e Orquestração

Backend em Python que estrutura o fluxo de dados e conecta a entrada de informações ao modelo de risco da Sprint anterior.
Organização do código em funções e módulos, com tratamento básico de exceções para garantir um fluxo estável.
Engenharia de Dados

Banco de dados (relacional e/ou não relacional) para persistir os dados recebidos e os scores de risco gerados.
Pipelines de preparação que mantenham os dados prontos para o modelo e garantam a integridade histórica para auditoria.
Integração com Fontes de Dados

Recebimento de dados de telemetria, ambiente e operação, por simulação ou por dispositivos reais, com validação da consistência das entradas.
Definição clara de como os dados chegam ao sistema e como são utilizados para alimentar o modelo preditivo.
Segurança da Informação

Controle de acesso e proteção das APIs ou serviços criados, com cuidados de integridade e proteção dos dados sensíveis.
Registros básicos de uso que permitam rastrear entradas, saídas e decisões do sistema.
Interface e Visualização

Dashboard básico ou relatório (em Python) que exiba os scores de risco e os alertas por equipamento, operação ou região.
Saídas interpretáveis e organizadas, priorizando a clareza para a tomada de decisão.
Documentação

README com a arquitetura integrada, o fluxo de dados de ponta a ponta e a justificativa das decisões técnicas.
Diagrama atualizado do pipeline, da coleta à apresentação do score.
 

5) ENTREGÁVEIS

5.1) Proposta Técnica Documentada via GitHub Privado

Nesta Sprint 3, deverá ser entregue a terceira etapa do projeto, correspondente à integração dos módulos em um protótipo funcional (MVP em cerca de 60%). O grupo deve atualizar o repositório privado no GitHub contendo:

Backend integrado: código Python que orquestra o fluxo, conectando a entrada de dados, o banco e o modelo de risco da Sprint anterior.
Banco de dados e pipelines: estrutura do banco (relacional ou não relacional) e os scripts de persistência dos dados e dos scores gerados.
Integração com as fontes: demonstração de como os dados de telemetria/ambiente/operação (simulados ou reais) chegam ao sistema e alimentam o modelo.
Camada de segurança: evidências do controle de acesso, da proteção das APIs e dos registros de uso aplicados.
Interface simples: prints ou demonstração do dashboard básico exibindo os scores de risco e os alertas.
Diagrama de arquitetura atualizado: desenho do fluxo de ponta a ponta (entrada → banco → modelo → saída).
Apresentação em vídeo (até 5 minutos): vídeo com narração humana demonstrando o fluxo integrado de ponta a ponta (entrada dos dados, geração do score e apresentação na interface) e explicando a arquitetura. Observação: o vídeo publicado deverá ser configurado como “não listado” no YouTube.
README atualizado: organização lógica do repositório, instruções de execução e descrição clara da evolução do projeto em relação à Sprint anterior, incluindo o link do vídeo.
O GitHub deve ser privado e compartilhado apenas com os tutores:
O GitHub deve ser privado e compartilhado com o perfil: fiap-tutoria (https://github.com/fiap-tutoria).
 

Dica para adicionar Collaborators:

No topo do menu superior do repositório no GitHub, clique em "Settings";
No menu lateral esquerdo, clique em "Collaborators" ou em "Manage Access" (depende se é público ou privado);
Clique no botão "Invite a collaborator";
Digite o nome de usuário ou e-mail da pessoa que você quer adicionar;
Quando aparecer o perfil certo, clique em "Add";
A pessoa vai receber um convite – ela precisa aceitar para ter acesso. Além disso, o invite tem vida útil de sete dias. O tutor vai estar atento para aceitar o seu convite dentro dos sete dias. Atenção: não enviar convite para outras pessoas que não seja apenas o(a) seu(sua) respectivo(a) tutor(a) e os integrantes do seu grupo.
  

5.2) Regras Gerais

Recomendamos a formação de grupos, entre 4 a 5 integrantes, pois o trabalho em equipe é fundamental para o desenvolvimento deste Challenge, refletindo a dinâmica real do mercado e permitindo a troca de conhecimentos entre diferentes perfis.
Não forme grupo com integrantes da outra sala. Isso vai inviabilizar a correção e o lançamento da nota;
O repositório no GitHub deve ser privado e não poderá sofrer alterações após a data limite de entrega. Caso o grupo decida manter seu repositório público, existe o risco de um outro grupo acessar suas ideias sem permissão. Se essa for a intenção do grupo, não precisa convidar o seu tutor como colaborador, e sim, apenas enviar o link;
Todos os integrantes devem contribuir para o desenvolvimento da proposta e ter responsabilidades definidas;
A entrega será avaliada com base em clareza, viabilidade técnica, coerência das escolhas e organização do repositório;
É permitido o uso de dados simulados e exemplos fictícios para ilustrar a proposta;
A proposta deve estar documentada em um README no GitHub com todas as informações listadas.
 

Dica: para reforçar a importância da colaboração e entender as boas práticas de trabalho em equipe, recomendamos assistir ao curso da Alura “Princípios do trabalho em equipe, relações colaborativas”, disponível na plataforma da Alura: https://www.alura.com.br/curso-online-principios-trabalho-equipe-relacao-colaborativa.