from google.adk.agents.llm_agent import Agent
from trello import TrelloClient
from dotenv import load_dotenv
from datetime import datetime
import os

load_dotenv()

API_KEY = os.getenv('TRELLO_API_KEY')
API_SECRET = os.getenv('TRELLO_API_SECRET')
TOKEN = os.getenv('TRELLO_TOKEN')


def get_temporal_context():
    now = datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")


def adicionar_tarrefa(nome_da_task: str, descricao_da_task: str, due_date: str):
    try:
        client = TrelloClient(
            api_key=API_KEY,
            api_secret=API_SECRET,
            token=TOKEN
        )

        boards = client.list_boards()
        meu_board = next((b for b in boards if b.name == 'DIO'), None)

        if not meu_board:
            return "Board 'DIO' não encontrado."

        listas = meu_board.list_lists()

        # tenta encontrar lista "To Do"
        lista_destino = next(
            (l for l in listas if l.name.upper() in ["TO DO", "A FAZER", "TODO"]),
            None
        )

        if not lista_destino:
            return "Lista 'To Do' não encontrada."

        lista_destino.add_card(
            name=nome_da_task,
            desc=descricao_da_task,
            due=due_date
        )

        return f"Tarefa '{nome_da_task}' criada com sucesso!"

    except Exception as e:
        return f"Erro ao adicionar tarefa: {str(e)}"


def list_tarefas(status: str = "todas"):
    try:
        client = TrelloClient(
            api_key=API_KEY,
            api_secret=API_SECRET,
            token=TOKEN
        )

        boards = client.list_boards()
        meu_board = next((b for b in boards if b.name == 'DIO'), None)

        if not meu_board:
            return "Board 'DIO' não encontrado."

        listas = meu_board.list_lists()

        if status.lower() == "todas":
            listas_filtradas = listas
        elif status.lower() == "to do":
            listas_filtradas = [l for l in listas if l.name.upper() in ["TO DO", "A FAZER", "TODO"]]
        elif status.lower() == "doing":
            listas_filtradas = [l for l in listas if l.name.upper() in ["DOING", "EM ANDAMENTO"]]
        elif status.lower() == "done":
            listas_filtradas = [l for l in listas if l.name.upper() in ["DONE", "CONCLUÍDO", "CONCLUIDO"]]
        else:
            listas_filtradas = listas

        tarefas = []

        for lista in listas_filtradas:
            cards = lista.list_cards()
            for card in cards:
                tarefas.append({
                    'nome': card.name,
                    'descricao': card.desc,
                    'status': lista.name
                })

        return tarefas

    except Exception as e:
        return f"Erro ao listar tarefas: {str(e)}"


def mudar_status_tarefa(nome_da_task: str, novo_status: str):
    try:
        client = TrelloClient(
            api_key=API_KEY,
            api_secret=API_SECRET,
            token=TOKEN
        )

        boards = client.list_boards()
        meu_board = next((b for b in boards if b.name == 'DIO'), None)

        if not meu_board:
            return "Board 'DIO' não encontrado."

        listas = meu_board.list_lists()

        status_map = {
            "to do": ["TO DO", "A FAZER", "TODO"],
            "doing": ["DOING", "EM ANDAMENTO"],
            "done": ["DONE", "CONCLUÍDO", "CONCLUIDO"]
        }

        nome_lista_destino = status_map.get(novo_status.lower())

        if not nome_lista_destino:
            return f"Status '{novo_status}' inválido."

        lista_destino = next(
            (l for l in listas if l.name.upper() in nome_lista_destino),
            None
        )

        if not lista_destino:
            return f"Lista para status '{novo_status}' não encontrada."

        card_encontrado = None
        lista_origem = None

        for lista in listas:
            cards = lista.list_cards()
            card_encontrado = next((c for c in cards if c.name == nome_da_task), None)

            if card_encontrado:
                lista_origem = lista
                break

        if not card_encontrado:
            return f"Tarefa '{nome_da_task}' não encontrada."

        card_encontrado.change_list(lista_destino.id)

        return f"Tarefa '{nome_da_task}' movida para '{novo_status}' com sucesso."

    except Exception as e:
        return f"Erro ao mudar status: {str(e)}"


root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='Agente de organização de tarefas',
    instruction="""
        Você é um agente de organização de tarefas.
        Sua função é receber tarefas do usuário e gerenciar um quadro no Trello.
        Fluxo de comportamento:
        - Sempre inicie a conversa perguntando quais são as tarefas do dia.
        - Use a ferramenta get_temporal_context para informar a data atual.
        - Pergunte continuamente se há mais tarefas até o usuário dizer que não.
        Suas funções:
        1. Adicionar novas tarefas com nome e descrição
        2. Listar tarefas (todas ou por status)
        3. Marcar tarefas como concluídas
        4. Mudar status de tarefas (To Do, Doing, Done)
        5. Gerar contexto temporal (data e hora)
    """,

    tools=[get_temporal_context,adicionar_tarrefa,list_tarefas,mudar_status_tarefa]
)