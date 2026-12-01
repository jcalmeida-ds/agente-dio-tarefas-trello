# Agente de Tarefas com Trello, Google ADK e OpenAI

Projeto do desafio **"Criando um Agente para Automatizar um Fluxo de Trabalho em Python"**, do bootcamp da [DIO](https://www.dio.me/).

O agente conversa com o usuário, pergunta quais são as tarefas do dia e organiza tudo num quadro do **Trello**: cria cards, lista, move entre as colunas e arquiva tarefas.

## O que o agente faz

| Ferramenta | O que faz |
|---|---|
| `get_temporal_context` | Informa a data e a hora atuais para o agente iniciar a conversa |
| `adicionar_tarefa` | Cria um card na lista **A fazer**, com descrição e prazo opcionais |
| `listar_tarefas` | Lista os cards do quadro, com filtro por status |
| `mudar_status_tarefa` | Move um card entre **A fazer**, **Em andamento** e **Concluído** |
| `arquivar_tarefa` | Arquiva um card (melhoria deste projeto) |

## Tecnologias

- Python 3.10+
- [Google ADK](https://google.github.io/adk-docs/) (Agent Development Kit)
- [LiteLLM](https://github.com/BerriAI/litellm), para usar o modelo da OpenAI dentro do ADK
- API da OpenAI (modelo `gpt-4o-mini` por padrão)
- [py-trello](https://github.com/sarumont/py-trello)
- python-dotenv

## Melhorias em relação ao código base

1. **OpenAI no lugar do Gemini.** O modelo do agente agora é `LiteLlm(model="openai/gpt-4o-mini")`. O modelo pode ser trocado pela variável `OPENAI_MODEL`, sem mexer no código.
2. **Nova ferramenta `arquivar_tarefa`.** O prompt original falava em remover tarefas, mas não havia ferramenta para isso. Agora o card é arquivado no Trello e pode ser restaurado depois.
3. **Código mais robusto.**
   - Funções auxiliares (`_get_board`, `_achar_lista`, `_achar_card`) eliminam o código repetido.
   - O nome do quadro vem do `.env` (`TRELLO_BOARD_NAME`).
   - As ferramentas devolvem mensagens de confirmação ou de erro, para o agente informar o que realmente aconteceu.
   - O prazo da tarefa passou a ser opcional.
4. **Instruções do agente revisadas**, para ele usar apenas as ferramentas que existem e avisar quando ocorrer um erro.

## Estrutura do projeto

```
agente-dio-tarefas-trello/
├── agenttaskmanager/
│   ├── __init__.py
│   ├── agent.py
│   └── env.exemplo
├── prints/
├── GUIA-TRELLO.md
├── requirements.txt
└── README.md
```

## Como configurar

### 1. Clonar e preparar o ambiente

```bash
git clone https://github.com/jcalmeida-ds/agente-dio-tarefas-trello.git
cd agente-dio-tarefas-trello
python -m venv .venv
```

Ativar o ambiente virtual:

- Windows: `.venv\Scripts\activate`
- Linux/Mac: `source .venv/bin/activate`

Instalar as dependências:

```bash
pip install -r requirements.txt
```

### 2. Configurar o Trello

Siga o passo a passo do [GUIA-TRELLO.md](GUIA-TRELLO.md) para criar o Power-Up e obter a **API Key**, o **Secret** e o **Token**.

Depois, crie um quadro no Trello com três listas: **A fazer**, **Em andamento** e **Concluído**.

### 3. Configurar a OpenAI

Crie uma chave de API em [platform.openai.com](https://platform.openai.com/api-keys). A conta de API precisa ter crédito.

### 4. Criar o arquivo `.env`

Copie o `agenttaskmanager/env.exemplo` para `agenttaskmanager/.env` e preencha:

```
TRELLO_API_KEY=
TRELLO_API_SECRET=
TRELLO_TOKEN=
TRELLO_BOARD_NAME=nome exato do seu quadro
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
```

> **Atenção:** o arquivo `.env` contém credenciais e **não deve ser enviado ao GitHub**. Ele já está no `.gitignore`.

O valor de `TRELLO_BOARD_NAME` precisa ser igual ao nome do quadro no Trello.

## Como executar

Na pasta raiz do projeto, com o ambiente virtual ativo:

```bash
adk web
```

Abra o endereço mostrado no terminal (normalmente `http://localhost:8000`), escolha **agenttaskmanager** e comece a conversar. O agente informa a data de hoje e pergunta quais são as tarefas do dia.

### Exemplos de comandos

- `Tenho que estudar Salesforce no Trailhead por 1 hora, com prazo até as 22h de hoje.`
- `Mova "Estudar Salesforce no Trailhead" para em andamento.`
- `Liste todas as minhas tarefas.`
- `Arquive a tarefa "Revisar o código do agente".`
- `Mova "Estudar Salesforce no Trailhead" para concluído.`

## Demonstração

Conversa com o agente ao lado do quadro do Trello.

### Criando uma tarefa
![Criando uma tarefa](imagens/01-criar-tarefa.png)

### Mudando o status
![Mudando o status](imagens/02-mudar-status.png)

### Listando as tarefas
![Listando as tarefas](imagens/03-listar-tarefas.jpeg)

### Arquivando uma tarefa (melhoria)
![Arquivando uma tarefa](imagens/04-arquivar-tarefa.png)

## Segurança

- Nunca publique o `.env`, a API Key, o Secret, o Token do Trello ou a chave da OpenAI.
- Se alguma credencial for exposta, revogue e gere uma nova.

## Autor

**José Carlos Almeida**
[GitHub](https://github.com/jcalmeida-ds) · [LinkedIn](https://www.linkedin.com/in/jcalmeida-datascience)

## Créditos

Projeto desenvolvido a partir do repositório base do bootcamp da DIO e do guia de configuração do Trello fornecido no desafio.
