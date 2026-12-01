from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm
from trello import TrelloClient
from dotenv import load_dotenv
from datetime import datetime
import os

load_dotenv()

# Credenciais e configurações (todas vindas do .env)
API_KEY = os.getenv('TRELLO_API_KEY')
API_SECRET = os.getenv('TRELLO_API_SECRET')
TOKEN = os.getenv('TRELLO_TOKEN')
BOARD_NAME = os.getenv('TRELLO_BOARD_NAME', 'DIO')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')

# Nomes aceitos para cada status (comparados em maiúsculas)
STATUS_LISTAS = {
    "a fazer": ["A FAZER", "TO DO", "TODO"],
    "em andamento": ["EM ANDAMENTO", "DOING"],
    "concluido": ["CONCLUÍDO", "CONCLUIDO", "DONE"],
}


# ---------------------------------------------------------------
# Funções auxiliares (não são ferramentas do agente)
# ---------------------------------------------------------------
def _get_board():
    """Conecta no Trello e devolve o quadro configurado."""
    client = TrelloClient(api_key=API_KEY, api_secret=API_SECRET, token=TOKEN)
    for board in client.list_boards():
        if board.name == BOARD_NAME:
            return board
    raise ValueError(f"Quadro '{BOARD_NAME}' não encontrado")


def _achar_lista(listas, status: str):
    """Acha a lista do quadro que corresponde ao status informado."""
    nomes = STATUS_LISTAS.get(status.lower())
    if not nomes:
        return None
    return next((l for l in listas if l.name.upper() in nomes), None)


def _achar_card(listas, nome_da_task: str):
    """Procura um card pelo nome em todas as listas. Devolve (card, lista)."""
    for lista in listas:
        for card in lista.list_cards():
            if card.name.lower() == nome_da_task.lower():
                return card, lista
    return None, None


# ---------------------------------------------------------------
# Ferramentas do agente
# ---------------------------------------------------------------
def get_temporal_context() -> str:
    """Retorna a data e a hora atuais, no formato AAAA/MM/DD HH:MM:SS."""
    return datetime.now().strftime('%Y/%m/%d %H:%M:%S')


def adicionar_tarefa(nome_da_task: str, descricao_da_task: str = "", due_date: str = "") -> str:
    """Cria um card na lista 'A Fazer'.

    Args:
        nome_da_task: título da tarefa.
        descricao_da_task: descrição opcional.
        due_date: prazo opcional em formato ISO 8601, ex.: 2026-11-28T18:00:00.
            Deixe vazio se a tarefa não tiver prazo.
    """
    try:
        board = _get_board()
        lista = _achar_lista(board.list_lists(), "a fazer")
        if not lista:
            return "❌ Lista 'A Fazer' não encontrada no quadro"

        lista.add_card(
            name=nome_da_task,
            desc=descricao_da_task,
            due=due_date if due_date else "null",
        )
        return f"✅ Tarefa '{nome_da_task}' criada em '{lista.name}'"
    except Exception as e:
        return f"❌ Erro: {str(e)}"


def listar_tarefas(status: str = "todas"):
    """Lista as tarefas do quadro.

    Args:
        status: 'todas', 'a fazer', 'em andamento' ou 'concluido'.
    """
    try:
        board = _get_board()
        listas = board.list_lists()

        if status.lower() in STATUS_LISTAS:
            lista = _achar_lista(listas, status)
            listas = [lista] if lista else []

        tarefas = []
        for lista in listas:
            for card in lista.list_cards():
                tarefas.append({
                    "nome": card.name,
                    "descricao": card.desc,
                    "vencimento": str(card.due) if card.due else None,
                    "status": lista.name,
                })
        return tarefas
    except Exception as e:
        return f"❌ Erro: {str(e)}"


def mudar_status_tarefa(nome_da_task: str, novo_status: str) -> str:
    """Move uma tarefa para outra lista.

    Args:
        nome_da_task: nome exato da tarefa.
        novo_status: 'a fazer', 'em andamento' ou 'concluido'.
    """
    try:
        board = _get_board()
        listas = board.list_lists()

        if novo_status.lower() not in STATUS_LISTAS:
            return "❌ Status inválido. Use: 'a fazer', 'em andamento' ou 'concluido'"

        lista_destino = _achar_lista(listas, novo_status)
        if not lista_destino:
            return f"❌ Lista para '{novo_status}' não encontrada no quadro"

        card, lista_origem = _achar_card(listas, nome_da_task)
        if not card:
            return f"❌ Card '{nome_da_task}' não encontrado"

        card.change_list(lista_destino.id)
        return f"✅ '{nome_da_task}': {lista_origem.name} → {lista_destino.name}"
    except Exception as e:
        return f"❌ Erro: {str(e)}"


# MELHORIA: arquivar tarefas (o prompt original prometia "remover",
# mas não existia ferramenta para isso)
def arquivar_tarefa(nome_da_task: str) -> str:
    """Arquiva (remove do quadro) uma tarefa. O card pode ser restaurado no Trello.

    Args:
        nome_da_task: nome exato da tarefa.
    """
    try:
        board = _get_board()
        card, lista = _achar_card(board.list_lists(), nome_da_task)
        if not card:
            return f"❌ Card '{nome_da_task}' não encontrado"

        card.set_closed(True)
        return f"🗂️ '{nome_da_task}' arquivada (estava em '{lista.name}')"
    except Exception as e:
        return f"❌ Erro: {str(e)}"


root_agent = Agent(
    model=LiteLlm(model=f"openai/{OPENAI_MODEL}"),
    name='root_agent',
    description='Agente de Organização de Tarefas',
    instruction="""
        Você é um agente de organização de tarefas que usa um quadro do Trello.

        Ao iniciar a conversa, chame a ferramenta get_temporal_context, informe a data
        de hoje e pergunte quais são as tarefas do dia. Crie um card para cada tarefa
        e continue perguntando se há mais alguma, até o usuário dizer que não há mais.

        Suas funções:
        1. Adicionar novas tarefas com nome, descrição e prazo opcional (adicionar_tarefa)
        2. Listar todas as tarefas ou filtrar por status (listar_tarefas)
        3. Mudar o status de uma tarefa: 'a fazer', 'em andamento' ou 'concluido' (mudar_status_tarefa)
        4. Arquivar tarefas que o usuário quiser remover (arquivar_tarefa)

        Regras:
        - Só use as ferramentas disponíveis; nunca diga que fez algo sem chamar a ferramenta.
        - Se a ferramenta devolver um erro (❌), explique o problema ao usuário.
        - Para arquivar ou mover, use o nome exato do card; se não souber, liste as tarefas antes.
        - Prazos devem ser enviados em formato ISO 8601 (ex.: 2026-11-28T18:00:00).
""",
    tools=[get_temporal_context, adicionar_tarefa, listar_tarefas, mudar_status_tarefa, arquivar_tarefa],
)