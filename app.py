
import streamlit as st
from google import genai
import asyncio
import edge_tts
import tempfile
import os
import moviepy
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips
from PIL import Image
import io

st.set_page_config(
    page_title="UGC Money Agent",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 UGC MONEY AGENT")
st.caption("Sua central inteligente de criação e vendas online")


@st.cache_resource
def conectar_ia():
    return genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


def gerar_ia(prompt):
    try:
        client = conectar_ia()
        resposta = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )
        return resposta.text
    except Exception as erro:
        return f"Não consegui gerar o conteúdo. Detalhes: {erro}"


def gerar_audio(texto, voz):
    vozes = {
        "Masculina": "pt-BR-AntonioNeural",
        "Feminina": "pt-BR-FranciscaNeural"
    }

    arquivo = tempfile.NamedTemporaryFile(
        suffix=".mp3",
        delete=False
    )
    caminho = arquivo.name
    arquivo.close()

    try:
        async def sintetizar():
            comunicador = edge_tts.Communicate(
                text=texto,
                voice=vozes[voz]
            )
            await comunicador.save(caminho)

        asyncio.run(sintetizar())

        with open(caminho, "rb") as audio:
            return audio.read()

    finally:
        if os.path.exists(caminho):
            os.remove(caminho)


def criar_video(imagens, audio_bytes):
    import tempfile
    from PIL import Image, ImageOps
    from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

    with tempfile.TemporaryDirectory() as pasta:
        caminhos = []

        for i, imagem in enumerate(imagens):
            caminho = os.path.join(pasta, f"imagem_{i}.jpg")

            foto = Image.open(imagem).convert("RGB")
            foto = ImageOps.fit(foto, (1080, 1920))
            foto.save(caminho, quality=90)

            caminhos.append(caminho)

        caminho_audio = os.path.join(pasta, "narracao.mp3")

        with open(caminho_audio, "wb") as arquivo:
            arquivo.write(audio_bytes)

        audio = AudioFileClip(caminho_audio)

        duracao_cena = audio.duration / len(caminhos)

        clips = [
            ImageClip(caminho).with_duration(duracao_cena)
            for caminho in caminhos
        ]

        video = concatenate_videoclips(clips, method="compose")
        video = video.with_audio(audio)

        caminho_video = os.path.join(pasta, "video_final.mp4")

        video.write_videofile(
            caminho_video,
            fps=24,
            codec="libx264",
            audio_codec="aac",
            logger=None
        )

        with open(caminho_video, "rb") as arquivo:
            resultado = arquivo.read()

        video.close()
        audio.close()

        return resultado


# MENU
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


# PAINEL INICIAL
if pagina == "Painel inicial":
    st.header("Bem-vindo ao seu agente!")
    st.write(
        "Sua central de produção de conteúdo e oportunidades digitais."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Investimento inicial", "R$ 0")
    col2.metric("Vídeos produzidos", "0")
    col3.metric("Vendas registradas", "0")

    st.info(
        "Primeira missão: encontrar um produto e criar seu primeiro vídeo."
    )


# ENCONTRAR PRODUTOS
elif pagina == "Encontrar produtos":
    st.header("🔎 Encontrar produtos")

    nicho = st.text_input(
        "Qual categoria deseja analisar?",
        "Acessórios para celular"
    )

    preco = st.number_input(
        "Preço máximo em reais",
        min_value=0.0,
        value=100.0
    )

    if st.button("Analisar oportunidades"):
        with st.spinner("Analisando oportunidades..."):
            prompt = f"""
            Você é um especialista em comércio eletrônico e TikTok Shop.

            Analise oportunidades de produtos para afiliados no Brasil.
            Categoria: {nicho}
            Preço máximo: R$ {preco}

            Apresente 5 ideias de produtos.
            Para cada um, avalie:
            - Público comprador
            - Problema que resolve
            - Potencial de conteúdo UGC
            - Concorrência provável
            - Possíveis argumentos de venda
            - Riscos

            Não invente dados de vendas, comissões ou tendências.
            Identifique o que precisa ser confirmado em pesquisa real.
            """

            st.markdown(gerar_ia(prompt))


# CRIAR VÍDEOS UGC
elif pagina == "Criar vídeos UGC":
    st.header("🎬 Criador de vídeos UGC")

    produto = st.text_input("Nome do produto")

    descricao = st.text_area(
        "Características e informações reais"
    )

    estilo = st.selectbox(
        "Estilo do vídeo",
        [
            "Demonstração",
            "Anúncio comercial",
            "Curiosidade",
            "Problema e solução"
        ]
    )

    duracao = st.selectbox(
        "Duração",
        ["15 segundos", "30 segundos", "60 segundos"]
    )

    voz = st.selectbox(
        "Escolha a voz da narração",
        ["Masculina", "Feminina"]
    )

    st.divider()
    st.subheader("🖼️ Imagens do produto")

    imagens_produto = st.file_uploader(
        "Envie as imagens que aparecerão no vídeo",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True
    )

    if st.button("Criar projeto de vídeo"):
        if produto and descricao:
            prompt = f"""
            Crie um projeto de vídeo UGC para TikTok Shop.

            Produto: {produto}
            Informações: {descricao}
            Estilo: {estilo}
            Duração: {duracao}

            Entregue:
            1. Gancho inicial.
            2. Roteiro com cenas.
            3. Narração.
            4. Textos na tela.
            5. Sugestões de imagens e cenas.
            6. Chamada para ação.

            Não invente testes, resultados ou características.
            """

            with st.spinner("Criando projeto..."):
                resultado = gerar_ia(prompt)

            st.session_state["projeto_video"] = resultado
            st.markdown(resultado)

            prompt_narracao = f"""
            Extraia do roteiro abaixo somente as falas
            que serão narradas.
            Não inclua títulos ou instruções de edição.
            Não invente frases.

            ROTEIRO:
            {resultado}
            """

            with st.spinner("Separando a narração..."):
                narracao = gerar_ia(prompt_narracao)

            st.session_state["texto_narracao"] = narracao

        else:
            st.warning(
                "Preencha o produto e suas informações."
            )

    st.divider()
    st.subheader("🎙️ Gerar narração")

    texto_narracao = st.text_area(
        "Texto que será narrado",
        placeholder="A narração aparecerá aqui automaticamente...",
        key="texto_narracao"
    )

    if st.button("🔊 Gerar áudio"):
        if texto_narracao.strip():
            with st.spinner("Gerando voz..."):
                try:
                    audio = gerar_audio(texto_narracao, voz)

                    st.session_state["audio_narracao"] = audio

                    st.audio(audio, format="audio/mp3")

                except Exception as erro:
                    st.error(f"Erro ao gerar áudio: {erro}")
        else:
            st.warning("Digite o texto da narração.")


# GERAR ROTEIROS
elif pagina == "Gerar roteiros":
    st.header("✍️ Gerador inteligente de roteiros")

    produto = st.text_input("Qual produto deseja vender?")

    publico = st.text_input(
        "Público-alvo",
        "Pessoas que procuram praticidade"
    )

    duracao = st.selectbox(
        "Duração",
        ["15 segundos", "30 segundos", "60 segundos"]
    )

    estilo = st.selectbox(
        "Estilo de venda",
        [
            "Persuasivo",
            "Natural e espontâneo",
            "Curioso",
            "Problema e solução"
        ]
    )

    if st.button("🚀 Gerar roteiro com IA"):
        if produto:
            prompt = f"""
            Você é o diretor criativo e roteirista especialista em vídeos UGC
            para TikTok Shop Brasil.

            Sua missão é criar roteiros que prendam a atenção, despertem interesse
            e incentivem a compra, usando português brasileiro natural.

            INFORMAÇÕES DO PRODUTO:
            Produto: {produto}
            Público-alvo: {publico}
            Duração: {duracao}
            Estilo: {estilo}

            REGRAS IMPORTANTES:
            - Não invente características, especificações ou benefícios.
            - Não invente avaliações, depoimentos ou experiências pessoais.
            - Se faltarem informações, trabalhe somente com o que foi fornecido.
            - Crie uma comunicação persuasiva, mas honesta.
            - Respeite o tempo escolhido para o vídeo.
            - Evite frases genéricas e repetitivas.

            ENTREGUE O PROJETO NESTA ESTRUTURA:

            1. IDEIA CENTRAL
            Explique em uma frase a estratégia do vídeo.

            2. GANCHO
            Crie uma frase impactante para os primeiros segundos.

            3. ROTEIRO COM TEMPO
            Divida o vídeo em cenas com:
            - Tempo de início e fim.
            - Imagem ou ação que deve aparecer.
            - Narração exata.
            - Texto curto na tela.

            4. DIREÇÃO DE EDIÇÃO
            Sugira cortes, zooms, transições e ritmo.

            5. CHAMADA PARA AÇÃO
            Crie uma chamada natural para clicar na sacolinha.

            6. LEGENDA
            Escreva uma legenda pronta para publicação.

            7. HASHTAGS
            Sugira cinco hashtags relevantes.

            8. CHECKLIST DE PUBLICAÇÃO
            Liste o que precisa ser conferido antes de publicar.

            Entregue um material organizado, profissional e pronto para produção.
            """

            with st.spinner("A inteligência artificial está trabalhando..."):
                resultado = gerar_ia(prompt)

            st.markdown("### Seu roteiro")
            st.markdown(resultado)

            st.session_state["ultimo_roteiro"] = resultado

            st.download_button(
                "Baixar roteiro",
                resultado,
                file_name="roteiro_ugc.txt"
            )

        else:
            st.warning("Digite o nome do produto.")


# MEUS PROJETOS
elif pagina == "Meus projetos":
    st.header("📁 Meus projetos")

    if "ultimo_roteiro" in st.session_state:
        st.subheader("Último roteiro criado")
        st.markdown(st.session_state["ultimo_roteiro"])
    else:
        st.info(
            "Seus projetos aparecerão aqui durante esta sessão."
        )


st.divider()
st.caption("UGC MONEY AGENT | Versão 1.1")
