
import streamlit as st

st.set_page_config(
    page_title="UGC Money Agent",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 UGC MONEY AGENT")
st.caption("Sua central inteligente de criação e vendas online")

st.sidebar.title("MENU")
pagina = st.sidebar.radio(
    "Escolha uma ferramenta:",
    [
        "Painel inicial",
        "Encontrar produtos",
        "Criar vídeos UGC",
        "Gerar roteiros",
        "Meus projetos"
    ]
)

if pagina == "Painel inicial":
    st.header("Bem-vindo ao seu agente!")
    st.write("Vamos transformar oportunidades em conteúdo e vendas.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Investimento inicial", "R$ 0")
    col2.metric("Vídeos produzidos", "0")
    col3.metric("Vendas registradas", "0")

    st.info("Primeiro objetivo: encontrar um produto e produzir nosso primeiro vídeo.")

elif pagina == "Encontrar produtos":
    st.header("🔎 Pesquisa de produtos")
    st.write("Prepare os critérios para encontrar produtos com potencial de venda.")

    nicho = st.text_input("Qual categoria deseja pesquisar?", "Acessórios para celular")
    preco = st.number_input("Preço máximo do produto (R$)", min_value=0.0, value=100.0)

    if st.button("Pesquisar oportunidades"):
        st.info("A pesquisa automática será conectada nesta próxima etapa.")
        st.write("Categoria:", nicho)
        st.write("Preço máximo: R$", preco)

elif pagina == "Criar vídeos UGC":
    st.header("🎬 Criador de vídeos UGC")

    produto = st.text_input("Nome do produto")
    descricao = st.text_area("Informações sobre o produto")

    estilo = st.selectbox(
        "Estilo do vídeo",
        ["Demonstração", "Anúncio comercial", "Curiosidade", "Problema e solução"]
    )

    if st.button("Preparar vídeo"):
        if produto:
            st.session_state["produto"] = produto
            st.session_state["descricao"] = descricao
            st.session_state["estilo"] = estilo
            st.success("Produto registrado para produção!")
        else:
            st.warning("Informe o nome do produto.")

elif pagina == "Gerar roteiros":
    st.header("✍️ Gerador de roteiros")
    produto = st.text_input("Produto para o roteiro")

    if st.button("Gerar roteiro"):
        if produto:
            st.text_area(
                "Roteiro inicial",
                f"Você já conhece {produto}?\n\n"
                "Imagine encontrar uma solução prática para o seu dia a dia.\n\n"
                "Conheça os detalhes desse produto e veja se ele combina com você!",
                height=200
            )
        else:
            st.warning("Digite o produto.")

elif pagina == "Meus projetos":
    st.header("📁 Meus projetos")
    st.write("Seus vídeos e campanhas aparecerão aqui nas próximas versões.")

st.divider()
st.caption("UGC MONEY AGENT | Versão 1.0")
