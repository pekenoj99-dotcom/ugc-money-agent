
import streamlit as st
from google import genai
import asyncio
import edge_tts
import tempfile
import os
from PIL import Image, ImageOps
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips


st.set_page_config(
    page_title="UGC MONEY AGENT",
    page_icon="🚀",
    layout="wide"
)


# CONFIGURAÇÃO DA IA

@st.cache_resource
def conectar_ia():
    return genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )


def gerar_ia(prompt):
    try:
        client = conectar_ia()

        resposta = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        return resposta.text

    except Exception as erro:
        return f"Erro ao gerar conteúdo: {erro}"


# GERAÇÃO DE ÁUDIO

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


# MONTAGEM DO VÍDEO

def criar_video(imagens, audio_bytes):

    if not imagens:
        raise ValueError("Envie pelo menos uma imagem.")

    if not audio_bytes:
        raise ValueError("Gere a narração primeiro.")

    clips = []
    audio = None
    video = None

    with tempfile.TemporaryDirectory() as pasta:

        caminhos = []

        for i, imagem in enumerate(imagens):

            imagem.seek(0)

            caminho = os.path.join(
                pasta,
                f"imagem_{i}.jpg"
            )

            foto = Image.open(imagem).convert("RGB")

            foto = ImageOps.fit(
                foto,
                (1080, 1920)
            )

            foto.save(caminho, quality=90)

            caminhos.append(caminho)

        caminho_audio = os.path.join(
            pasta,
            "narracao.mp3"
        )

        with open(caminho_audio, "wb") as arquivo:
            arquivo.write(audio_bytes)

        audio = AudioFileClip(caminho_audio)

        duracao_cena = audio.duration / len(caminhos)

        for caminho in caminhos:

            clip = ImageClip(caminho).with_duration(
                duracao_cena
            )

            clips.append(clip)

        video = concatenate_videoclips(
            clips,
            method="compose"
        )

        video = video.with_audio(audio)

        caminho_video = os.path.join(
            pasta,
            "video_final.mp4"
        )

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

        for clip in clips:
            clip.close()

        return resultado


# MENU LATERAL

st.sidebar.title("🚀 UGC MONEY AGENT")

pagina = st.sidebar.radio(
    "MENU",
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

    st.title("🚀 UGC MONEY AGENT")

    st.subheader("Sua central de criação de conteúdo")

    st.write(
        "Crie roteiros, narrações e vídeos para divulgar produtos."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Investimento inicial", "R$ 0")
    col2.metric("Criação de conteúdo", "IA")
    col3.metric("Formato de vídeo", "9:16")

    st.info(
        "Comece escolhendo um produto e criando seu primeiro vídeo."
    )


# ENCONTRAR PRODUTOS

elif pagina == "Encontrar produtos":

    st.title("🔎 Encontrar produtos")

    nicho = st.text_input(
        "Qual categoria deseja analisar?",
        "Acessórios para celular"
    )

    preco = st.number_input(
        "Preço máximo em reais",
        min_value=0.0,
        value=100.0
    )

    if st.button("🔍 Analisar oportunidades"):

        prompt = f"""
        Você é um especialista em comércio eletrônico
        e TikTok Shop Brasil.

        Analise oportunidades de produtos para afiliados.

        Categoria: {nicho}
        Preço máximo: R$ {preco}

        Apresente cinco ideias de produtos.

        Para cada produto, informe:
        - Público comprador.
        - Problema que resolve.
        - Potencial para vídeos UGC.
        - Ideias de conteúdo.
        - Possíveis argumentos de venda.
        - Riscos e pontos de atenção.

        Não invente dados de vendas, comissões ou tendências.
        """

        with st.spinner("Analisando..."):
            resultado = gerar_ia(prompt)

        st.markdown(resultado)


# CRIAR VÍDEOS UGC

elif pagina == "Criar vídeos UGC":

    st.title("🎬 Criador de vídeos UGC")

    produto = st.text_input(
        "Nome do produto"
    )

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
        "Duração desejada",
        [
            "15 segundos",
            "30 segundos",
            "60 segundos"
        ]
    )

    voz = st.selectbox(
        "Voz da narração",
        [
            "Masculina",
            "Feminina"
        ]
    )

    st.divider()

    st.subheader("🖼️ Imagens do produto")

    imagens_produto = st.file_uploader(
        "Envie as imagens para o vídeo",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True
    )

    if imagens_produto:

        st.write(
            f"Imagens selecionadas: {len(imagens_produto)}"
        )

        colunas = st.columns(min(len(imagens_produto), 3))

        for i, imagem in enumerate(imagens_produto):

            with colunas[i % len(colunas)]:
                st.image(
                    imagem,
                    caption=f"Imagem {i + 1}",
                    use_container_width=True
                )

    st.divider()

    if st.button("🚀 Criar projeto de vídeo"):

        if produto.strip() and descricao.strip():

            prompt = f"""
            Você é um diretor criativo especialista
            em vídeos UGC para TikTok Shop Brasil.

            Produto: {produto}
            Informações reais: {descricao}
            Estilo: {estilo}
            Duração: {duracao}

            Crie um projeto com:

            1. Ideia central.
            2. Gancho inicial.
            3. Roteiro dividido em cenas.
            4. Narração exata.
            5. Texto na tela.
            6. Sugestões de imagens.
            7. Direção de edição.
            8. Chamada para ação.

            Não invente testes, resultados, avaliações,
            depoimentos ou características do produto.
            Use somente as informações fornecidas.
            """

            with st.spinner("Criando projeto com IA..."):

                resultado = gerar_ia(prompt)

            st.session_state["projeto_video"] = resultado

            st.markdown("### Seu projeto")
            st.markdown(resultado)

            prompt_narracao = f"""
            Extraia somente as falas que serão narradas
            no roteiro abaixo.

            Não inclua títulos ou instruções de edição.
            Não invente frases.

            ROTEIRO:
            {resultado}
            """

            with st.spinner("Preparando narração..."):

                narracao = gerar_ia(prompt_narracao)

            st.session_state["texto_narracao"] = narracao

        else:

            st.warning(
                "Preencha o nome e as informações do produto."
            )

    st.divider()

    st.subheader("🎙️ Gerar narração")

    texto_narracao = st.text_area(
        "Texto que será narrado",
        placeholder="A narração aparecerá aqui...",
        key="texto_narracao"
    )

    if st.button("🔊 Gerar áudio"):

        if texto_narracao.strip():

            with st.spinner("Gerando narração..."):

                try:

                    audio = gerar_audio(
                        texto_narracao,
                        voz
                    )

                    st.session_state["audio_narracao"] = audio

                    st.success("Narração criada!")

                except Exception as erro:

                    st.error(f"Erro ao gerar áudio: {erro}")

        else:

            st.warning("Digite o texto da narração.")

    if "audio_narracao" in st.session_state:

        st.audio(
            st.session_state["audio_narracao"],
            format="audio/mp3"
        )

    st.divider()

    st.subheader("🎞️ Montagem automática do vídeo")

    st.write(
        "As imagens serão distribuídas ao longo da narração "
        "em formato vertical."
    )

    if st.button("🎬 GERAR VÍDEO MP4"):

        if not imagens_produto:

            st.warning("Envie as imagens do produto.")

        elif "audio_narracao" not in st.session_state:

            st.warning("Gere a narração antes de montar o vídeo.")

        else:

            try:

                with st.spinner("Montando seu vídeo..."):

                    video_bytes = criar_video(
                        imagens_produto,
                        st.session_state["audio_narracao"]
                    )

                st.session_state["video_final"] = video_bytes

                st.success("Vídeo criado com sucesso!")

            except Exception as erro:

                st.error(f"Erro ao montar vídeo: {erro}")

    if "video_final" in st.session_state:

        st.video(
            st.session_state["video_final"]
        )

        st.download_button(
            "⬇️ BAIXAR VÍDEO MP4",
            data=st.session_state["video_final"],
            file_name="meu_video_ugc.mp4",
            mime="video/mp4"
        )


# GERAR ROTEIROS

elif pagina == "Gerar roteiros":

    st.title("✍️ Gerador inteligente de roteiros")

    produto = st.text_input(
        "Qual produto deseja vender?"
    )

    publico = st.text_input(
        "Público-alvo",
        "Pessoas que procuram praticidade"
    )

    duracao = st.selectbox(
        "Duração do roteiro",
        [
            "15 segundos",
            "30 segundos",
            "60 segundos"
        ]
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

        if produto.strip():

            prompt = f"""
            Você é especialista em roteiros UGC
            para TikTok Shop Brasil.

            Produto: {produto}
            Público: {publico}
            Duração: {duracao}
            Estilo: {estilo}

            Crie:

            1. Ideia central.
            2. Gancho inicial.
            3. Roteiro com tempo por cena.
            4. Narração exata.
            5. Texto na tela.
            6. Direção de edição.
            7. Chamada para ação.
            8. Legenda.
            9. Cinco hashtags.
            10. Checklist de publicação.

            Não invente características, testes,
            avaliações ou experiências pessoais.
            """

            with st.spinner("A IA está criando seu roteiro..."):

                resultado = gerar_ia(prompt)

            st.markdown("### Seu roteiro")
            st.markdown(resultado)

            st.session_state["ultimo_roteiro"] = resultado

            st.download_button(
                "⬇️ Baixar roteiro",
                data=resultado,
                file_name="roteiro_ugc.txt",
                mime="text/plain"
            )

        else:

            st.warning("Digite o nome do produto.")


# MEUS PROJETOS

elif pagina == "Meus projetos":

    st.title("📁 Meus projetos")

    if "projeto_video" in st.session_state:

        st.subheader("Último projeto UGC")

        st.markdown(
            st.session_state["projeto_video"]
        )

    if "ultimo_roteiro" in st.session_state:

        st.subheader("Último roteiro")

        st.markdown(
            st.session_state["ultimo_roteiro"]
        )

    if "video_final" in st.session_state:

        st.subheader("Último vídeo")

        st.video(
            st.session_state["video_final"]
        )

        st.download_button(
            "Baixar vídeo",
            data=st.session_state["video_final"],
            file_name="meu_video_ugc.mp4",
            mime="video/mp4"
        )

    if not any(
        chave in st.session_state
        for chave in [
            "projeto_video",
            "ultimo_roteiro",
            "video_final"
        ]
    ):

        st.info(
            "Seus projetos aparecerão aqui durante esta sessão."
        )


st.divider()

st.caption(
    "UGC MONEY AGENT | Versão 2.0"
)
