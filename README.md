# AgendaMax API - Sistema de Gestão e Agendamentos

O **AgendaMax** é uma API RESTful desenvolvida com **FastAPI** para a gestão e agendamento de atendimentos em salões de beleza e barbearias. O sistema foi totalmente conteinerizado utilizando **Docker** e integrado a um banco de dados **PostgreSQL**, seguindo rigorosamente os padrões de arquitetura em camadas e as boas práticas de desenvolvimento de software backend.

---

## 🏛️ Arquitetura do Projeto

O projeto foi estruturado seguindo o padrão de **Separação de Conceitos (SoC)**, dividindo a aplicação em camadas isoladas para facilitar a manutenção, testabilidade e extensibilidade:

```text
trabalho-avaliativo/
├── app/
│ ├── core/ # Configurações globais e conexão com o banco (config.py)
│ ├── models/ # Modelos físicos do SQLAlchemy (models.py)
│ ├── schemas/ # Validações de entrada e saída do Pydantic (schema.py)
│ ├── repositories/ # Camada de persistência e consultas isoladas (repository.py)
│ ├── services/ # Camada de regras e inteligência de negócio (service.py)
│ ├── routers/ # Controladores e Endpoints da API (router.py)
│ └── main.py # Ponto de entrada da aplicação FastAPI
├── docker-compose.yml # Orquestração dos contêineres (API e Banco)
├── Dockerfile # Instruções de montagem da imagem Linux da API
└── requirements.txt # Dependências do ecossistema Python
```

🎯 Regras de Negócio (RN) do AgendaMax

| Campo             | Detalhe                                                                                                                                 |
| :---------------- | :-------------------------------------------------------------------------------------------------------------------------------------- |
| **Identificador** | RN-001                                                                                                                                  |
| **Nome**          | Bloqueio de Choque de Horários do Mesmo Profissional                                                                                    |
| **Gatilho**       | Ao criar um novo agendamento (`POST /agendamentos`)                                                                                     |
| **Pré-condição**  | O cliente, o profissional e o serviço informados devem existir previamente no banco                                                     |
| **Ação**          | O sistema consulta a base para verificar se o profissional escolhido já possui algum agendamento ativo na mesma data e hora solicitadas |
| **Violação**      | `409 Conflict` - `{"detail": "O profissional escolhido já possui um agendamento ativo neste horário."}`                                 |

| Campo             | Detalhe                                                                                                                                       |
| :---------------- | :-------------------------------------------------------------------------------------------------------------------------------------------- |
| **Identificador** | RN-002                                                                                                                                        |
| **Nome**          | Impedir E-mails Duplicados no Cadastro de Clientes                                                                                            |
| **Gatilho**       | Ao cadastrar um novo cliente (`POST /clientes`)                                                                                               |
| **Pré-condição**  | Nenhuma                                                                                                                                       |
| **Ação**          | O sistema consulta a tabela de clientes buscando pelo e-mail fornecido. Se o e-mail já estiver associado a outra conta, a inserção é abortada |
| **Violação**      | `400 Bad Request` - `{"detail": "Já existe um cliente cadastrado com este e-mail."}`                                                          |

| Campo             | Detalhe                                                                                                                                                  |
| :---------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Identificador** | RN-003                                                                                                                                                   |
| **Nome**          | Validação Estrita de Formato de E-mail de Clientes                                                                                                       |
| **Gatilho**       | Ao enviar os dados de um cliente (`POST /clientes`)                                                                                                      |
| **Pré-condição**  | O payload da requisição deve conter o campo email                                                                                                        |
| **Ação**          | A camada de Schema valida sintaticamente o endereço através do validador integrado (`EmailStr`), garantindo a estrutura correta antes de acionar o banco |
| **Violação**      | `422 Unprocessable Entity` - `{"detail": [{"type": "value_error", "loc": ["body", "email"], "msg": "value is not a valid email address..."}]}`           |

| Campo             | Detalhe                                                                                                                                                                                      |
| :---------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Identificador** | RN-004                                                                                                                                                                                       |
| **Nome**          | Restrição de Horário de Funcionamento do Estabelecimento                                                                                                                                     |
| **Gatilho**       | Ao tentar registrar um agendamento (`POST /agendamentos`)                                                                                                                                    |
| **Pré-condição**  | O campo data_hora deve ser fornecido em formato ISO datetime válido                                                                                                                          |
| **Ação**          | A camada de Schema verifica se o componente de hora (hour) está contido dentro do período de atendimento comercial permitido (das 08:00 às 19:00)                                            |
| **Violação**      | `422 Unprocessable Entity` - `{"detail": [{"type": "value_error", "loc": ["body", "data_hora"], "msg": "Value error, Os agendamentos só podem ser feitos no horário de funcionamento..."}]}` |

| Campo             | Detalhe                                                                                                                                                   |
| :---------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Identificador** | RN-005                                                                                                                                                    |
| **Nome**          | Impedir Alteração de Agendamentos Retroativos                                                                                                             |
| **Gatilho**       | Ao atualizar o status de um agendamento (`PATCH /agendamentos/{id}/status`)                                                                               |
| **Pré-condição**  | O agendamento correspondente ao ID informado deve existir no banco de dados                                                                               |
| **Ação**          | O sistema valida se a data/hora original do compromisso é anterior ao momento presente (`datetime.now()`), impedindo a modificação de históricos passados |
| **Violação**      | `400 Bad Request` - `{"detail": "Não é permitido alterar o status de um agendamento que já foi realizado no passado."}`                                   |

🛠️ Tecnologias Utilizadas
FastAPI (Python 3.11)

SQLAlchemy (ORM para mapeamento de dados)

Pydantic (Validação de tipos e dados com email-validator)

PostgreSQL 15 (Banco de dados relacional robusto)

Docker & Docker Compose (Isolamento completo do ambiente)

🚀 Como Executar o Projeto
Certifique-se de ter o Docker e o Docker Compose instalados em sua máquina.

1. Subir os Contêineres
   Na raiz do projeto (onde está o arquivo docker-compose.yml), execute o comando abaixo para construir a imagem e iniciar os serviços:
   docker compose up --build
   Este comando instalará todas as dependências isoladas no contêiner Linux e iniciará o banco PostgreSQL juntamente com o servidor Uvicorn.

2. Verificar a Criação das Tabelas
   O sistema conta com DDL automático acoplado à inicialização da API. Para inspecionar e comprovar que as tabelas foram criadas com sucesso dentro do contêiner do banco, execute no terminal:

docker compose exec db psql -U user -d agendamax -c "\dt"

🧪 Como Testar a Aplicação (Documentação Swagger)
A API gera automaticamente a documentação interativa dos endpoints. Com os contêineres ativos, acesse o endereço abaixo no seu navegador:

🔗 http://localhost:8000/docs

Fluxo Recomendado de Testes no Swagger:
Cadastrar Cliente (POST /clientes): Envie os dados do cliente. O sistema possui validação de formato de e-mail e impede cadastros duplicados.

Cadastrar Profissional (POST /profissionais): Insira o nome e a especialidade do colaborador.

Cadastrar Serviço (POST /servicos): Cadastre um serviço atrelando o preço, a duração em minutos e a categoria.

Efetuar Agendamento (POST /agendamentos): Mapeie o atendimento usando os IDs gerados nos passos anteriores.

Para testar a RN-001: Tente executar exatamente o mesmo agendamento duas vezes seguidas e veja o erro 409 ser disparado pelo Service.

Para testar a RN-004: Tente agendar um atendimento para as 23:00h e veja o Pydantic barrarem a requisição antes de tocar no banco.

```efefe

```

## 🧠 Justificativas Arquiteturais e Decisões de Projeto

Abaixo estão detalhadas as decisões técnicas e de modelagem adotadas no desenvolvimento do **AgendaMax**, estruturadas para responder aos requisitos de consistência, robustez e regras de domínio.

---

### 1. Modelagem dos Relacionamentos no Banco de Dados

O domínio do sistema centraliza-se na entidade `Agendamento`, que atua como o ponto de interseção e consolidação das operações. Optou-se pela utilização de **Chaves Estrangeiras (FK)** estabelecendo relacionamentos de cardinalidade **1:N** (Um para Muitos) conectando as entidades `Clientes`, `Profissionais` e `Serviços` a cada registro de atendimento.

- **Por que dessa forma:** Um cliente pode realizar múltiplos agendamentos ao longo do tempo, um profissional pode gerenciar uma agenda com diversos horários e um serviço pode ser executado repetidas vezes. Contudo, _cada agendamento individual pertence obrigatoriamente a apenas um cliente, um profissional e um serviço em uma janela de tempo específica_. Centralizar as referências na tabela de agendamentos assegura a integridade referencial do banco de dados relacional e impede a existência de registros órfãos ou inconsistentes.

---

### 2. Validações: Pydantic (Validators) vs. Camada de Serviço

Adotou-se o princípio arquitetural da separação de responsabilidades, segregando de forma clara as validações de **Formato/Sintaxe** das validações de **Domínio/Regra de Negócio**.

- **No Pydantic (Schemas/Validators):** Ficaram concentradas as validações estruturais e sintáticas. Elas dependem exclusivamente dos dados brutos enviados na requisição HTTP (ex: checar se o formato do e-mail possui `@`, se o telefone contém apenas caracteres numéricos ou se a data segue o padrão ISO). O Pydantic bloqueia payloads inválidos na camada de entrada, evitando desperdício de processamento.
- **Na Camada de Serviço (`AgendaMaxService`):** Ficaram concentradas as validações de estado e persistência, que exigem consultas ao banco de dados ou avaliações de regras complexas do ecossistema (ex: verificar se um e-mail já está duplicado no banco, se o profissional escolhido possui choque de horário ou se a alteração solicitada viola o fluxo de estados). A camada de dados e de negócios deve ser agnóstica à validação de payloads.

---

### 3. Evolução do Domínio e Necessidade da Migration 2

A aplicação de migrações sequenciais via Alembic reflete diretamente o amadurecimento e o refinamento do entendimento do modelo de negócios do salão/barbearia durante o ciclo de desenvolvimento.

- **O que mudou no entendimento:** Inicialmente, o mapeamento tratava os serviços de forma estática e excessivamente específica (com termos fixos como `Manicure`). O refinamento do domínio demonstrou a necessidade de uma abstração mais genérica e expansível, alterando a nomenclatura de categoria para `Unhas`, permitindo englobar sub-serviços (pedicure, alongamento, esmaltação). Além disso, a evolução do sistema exigiu a introdução do campo `status` nos agendamentos, permitindo o rastreamento em tempo real do ciclo de vida de um atendimento, requisito mandatório para aplicar as regras de bloqueio de concorrência.

---

### 4. Tratamento de Concorrência (Race Conditions)

Em ambientes de alta concorrência — como sistemas de agendamento online —, existe o risco iminente de dois usuários tentarem reservar o mesmo profissional no mesmo milissegundo. O sistema deve garantir que apenas uma operação seja consolidada e a outra falhe de forma controlada.

- **Comportamento Adotado/Argumentação:** O comportamento correto implementado baseia-se na aplicação de travas no nível de transação do banco de dados (usando estratégias como `SELECT FOR UPDATE` no SQLAlchemy ou restrições de unicidade compostas). No momento em que a rota recebe as requisições simultâneas, o banco processa sequencialmente por ordem de chegada na transação. A primeira requisição obtém sucesso na persistência, enquanto a segunda falha ao detectar que o slot de tempo já foi preenchido, disparando imediatamente uma exceção rica do tipo `BusinessException(error_code="RESERVATION_CONFLICT")` com `HTTP 400`, sem corromper o estado dos dados.

---

### 5. Ciclo de Vida de Agendamentos e Estados Terminais

O gerenciamento do fluxo de atendimento do AgendaMax passa por transições de estado controladas, onde os estados **`Cancelado`** e **`Concluído`** são definidos estritamente como **Estados Terminais**.

- **Por que não faz sentido retornar de um estado terminal:** Estados terminais representam o encerramento do ciclo de vida de um processo de negócio. Se um agendamento foi marcado como `Concluído`, o serviço foi efetivamente prestado, o faturamento foi computado e a auditoria de histórico foi gerada. Se foi `Cancelado`, a vaga foi permanentemente devolvida ao ecossistema para ocupação de outros clientes. Permitir a reversão ou modificação a partir de um estado terminal geraria inconsistência financeira crônica, quebra nas regras de auditoria e brechas de segurança no histórico do estabelecimento. Conforme ditado pela regra de negócio `RN-005`, modificações retroativas são estritamente bloqueadas.

## ⚠️ Tratamento de Cenários de Borda (Edge Cases)

O **AgendaMax** identifica e trata nativamente cenários críticos de borda para garantir a consistência dos dados e evitar estados inválidos no sistema:

1. **Modificação de Entidade em Estado Terminal (RN-005):** Tentativas de alterar dados ou reabrir agendamentos que já foram concluídos ou pertencem ao passado são interceptadas na camada de serviço. O sistema barra a mutação e retorna o código `PAST_RESERVATION_MODIFICATION_DENIED`, protegendo a integridade do histórico financeiro e operacional do estabelecimento.
2. **Exclusão de Entidade Pai com Vínculos Ativos:** O sistema impede a remoção física de `Clientes` ou `Profissionais` que possuam agendamentos futuros ativos no sistema (`FOREIGN_KEY_VIOLATION_PARENT_HAS_CHILDREN`). Isso evita a quebra de integridade referencial no banco de dados e impede a existência de consultas órfãs na API.
3. **Sobreposição Absoluta de Horários (RN-001):** O ecossistema valida o cruzamento da chave composta `profissional_id` + `data_hora` antes de efetivar qualquer inserção. Caso haja colisão exata, a operação sofre rollback imediato e retorna o código descritivo `RESERVATION_CONFLICT`.
