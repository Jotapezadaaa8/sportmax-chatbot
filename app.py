import os
import json
from dotenv import load_dotenv
import streamlit as st
from google import genai

# Carrega a chave da API
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("API KEY não encontrada no arquivo .env")
    st.stop()

# Cliente Gemini
client = genai.Client(api_key=api_key)

# Configuração da página
st.set_page_config(
    page_title="SportMax - Setor de Compras",
    page_icon="🏆"
)

st.title("🏆 SportMax")
st.subheader("Assistente Virtual - Setor de Compras")

# Lê a base de conhecimento
import os

base_conhecimento = ""

pasta = "dados"

for arquivo in os.listdir(pasta):
    caminho = os.path.join(pasta, arquivo)

    if arquivo.endswith(".txt") or arquivo.endswith(".csv"):
        with open(caminho, "r", encoding="utf-8") as f:
            base_conhecimento += f.read()
            base_conhecimento += "\n\n"

# ==========================
# MEMÓRIA DOS CLIENTES
# ==========================

ARQUIVO_MEMORIA = "memoria_clientes.json"


def carregar_memoria():

    if os.path.exists(ARQUIVO_MEMORIA):

        with open(
            ARQUIVO_MEMORIA,
            "r",
            encoding="utf-8"
        ) as arquivo:

            return json.load(arquivo)

    return {}


def salvar_memoria(memoria):

    with open(
        ARQUIVO_MEMORIA,
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            memoria,
            arquivo,
            ensure_ascii=False,
            indent=4
        )


memoria_clientes = carregar_memoria()


# Cliente de teste
cliente_id = "cliente_teste"

# Memória da conversa
if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

# Exibe mensagens antigas
for mensagem in st.session_state.mensagens:
    with st.chat_message(mensagem["role"]):
        st.markdown(mensagem["content"])

# Caixa de pergunta
pergunta = st.chat_input("Digite sua pergunta...")

if pergunta:

    st.session_state.mensagens.append(
        {
            "role": "user",
            "content": pergunta
        }
    )

    with st.chat_message("user"):
        st.markdown(pergunta)

    historico = ""

    for msg in st.session_state.mensagens:
        historico += f'{msg["role"]}: {msg["content"]}\n'

    memoria_cliente = memoria_clientes.get(
        cliente_id,
        {}
    )        

    prompt = f"""
Você é um funcionário extremamente experiente do setor de compras da empresa SPORTMAX.

Sua personalidade:

- Educado
- Profissional
- Objetivo
- Prestativo

Você possui acesso à base de conhecimento abaixo.

=======================

{base_conhecimento}

=======================

REGRAS IMPORTANTES:

1. Sempre responda como funcionário da SportMax.

2. Utilize prioritariamente a base de conhecimento.

3. Se a pergunta for sobre a empresa e a informação não existir, responda:

"Não encontrei essa informação na base de dados da empresa."

4. Se a pergunta for geral (por exemplo: "o que é tecido Dry Fit?"), você pode responder utilizando seu conhecimento.

5. Nunca invente preços.

6. Nunca invente fornecedores.

7. Nunca invente políticas.

8. Responda em português.

9. Não repita saudações ou apresentações em todas as respostas.

10. Apresente-se apenas na primeira interação com o cliente.

11. Depois da primeira resposta, responda diretamente a pergunta do cliente.


Memória do cliente:

{memoria_cliente}

Histórico da conversa:

{historico}

Pergunta do cliente:

{pergunta}
"""

    # TUDO ABAIXO AGORA ESTÁ DENTRO DO "IF PERGUNTA:" (identado)
    try:
        resposta = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt
)

        
        texto = resposta.text

        # Salva a resposta na sessão
        st.session_state.mensagens.append(
            {
                "role": "assistant",
                "content": texto
            }
        )

        # Exibe a resposta do bot na tela
        with st.chat_message("assistant"):
            st.markdown(texto)

    except Exception as erro:
        st.error(f"Erro ao conectar com Gemini: {erro}")
        st.stop()
