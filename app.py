
import streamlit as st
import asyncio
import edge_tts
import tempfile
import os
import textwrap
import io
import numpy as np

from google import genai
from PIL import Image, ImageOps, ImageDraw, ImageFont

from moviepy import (
    ImageClip,
    AudioFileClip,
    CompositeAudioClip,
    CompositeVideoClip,
    concatenate_videoclips,
    vfx,
)


# ==========================================
# CONFIGURAÇÃO
# ==========================================

st.set_page_config(
    page_title="UGC MONEY AGENT",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 UGC MONEY AGENT 3.0")
st.caption("Seu assistente inteligente para criar vídeos UGC e anúncios.")


# ==========================================
# MEMÓRIA DA SESSÃO
# ==========================================

chaves = [
    "projeto_video",
    "texto_narracao",
    "audio_narracao",
    "video_final",
    "ultimo_roteiro",
]

for chave in chaves:
    if chave not in st.session_state:
        st.session_state[chave] = None


# ==========================================
# INTELIGÊNCIA ARTIFICIAL
# ==========================================

def conectar_ia():
    return genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )


def gerar_ia(prompt):
    try:
        cliente = conectar_ia()

        resposta = cliente.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        return resposta.text

    except Exception as erro:
        return f"ERRO AO GERAR CONTEÚDO: {erro}"


# ==========================================
# GERAR NARRAÇÃO
# ==========================================

def gerar_audio(texto, voz):
    vozes = {
        "Masculina": "pt-BR-AntonioNeural",
        "Feminina": "pt-BR-FranciscaNeural",
    }

    async def criar():
        with tempfile.NamedTemporaryFile(
            suffix=".mp3",
            delete=False
        ) as arquivo:
            caminho = arquivo.name

        comunicador = edge_tts.Communicate(
            texto,
            vozes[voz]
        )

        await comunicador.save(caminho)

        with open(caminho, "rb") as arquivo:
            resultado = arquivo.read()

        os.remove(caminho)

        return resultado

    return asyncio.run(criar())


# ==========================================
# FONTE DAS LEGENDAS
# ==========================================

def carregar_fonte(tamanho):
    caminhos = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]

    for caminho in caminhos:
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)

    return ImageFont.load_default()


# ==========================================
# CRIAR IMAGEM DE LEGENDA
# ==========================================

def criar_legenda(texto):
    largura = 1000
    altura = 230

    imagem = Image.new(
        "RGBA",
        (largura, altura),
        (0, 0, 0, 0)
    )

    desenho = ImageDraw.Draw(imagem)

    fonte = carregar_fonte(48)

    linhas = textwrap.wrap(texto, width=28)

    if len(linhas) > 2:
        linhas = linhas[:2]

    caixas = [
        desenho.textbbox((0, 0), linha, font=fonte)
        for linha in linhas
    ]

    alturas = [
        caixa[3] - caixa[1]
        for caixa in caixas
    ]

    altura_texto = sum(alturas) + (len(linhas) - 1) * 15

    inicio_y = (altura - altura_texto) // 2

    desenho.rounded_rectangle(
        (20, 15, largura - 20, altura - 15),
        radius=25,
        fill=(0, 0, 0, 185)
    )

    y = inicio_y

    for linha, caixa, altura_linha in zip(
        linhas,
        caixas,
        alturas
    ):
        largura_texto = caixa[2] - caixa[0]

        x = (largura - largura_texto) // 2

        desenho.text(
            (x, y),
            linha,
            font=fonte,
            fill="white",
            stroke_width=2,
            stroke_fill="black"
        )

        y += altura_linha + 15

    return np.array(imagem)


# ==========================================
# DIVIDIR TEXTO PARA LEGENDAS
# ==========================================

def dividir_legendas(texto, duracao):
    palavras = texto.split()

    if not palavras:
        return []

    tamanho_bloco = 5

    blocos = [
        palavras[i:i + tamanho_bloco]
        for i in range(0, len(palavras), tamanho_bloco)
    ]

    total_palavras = len(palavras)

    legendas = []
    tempo_atual = 0

    for bloco in blocos:
        frase = " ".join(bloco)

        tempo = duracao * len(bloco) / total_palavras

        legendas.append({
            "texto": frase,
            "inicio": tempo_atual,
            "duracao": tempo
        })

        tempo_atual += tempo

    return legendas


# ==========================================
# GERAR VÍDEO COMPLETO
# ==========================================

def criar_video(
    imagens,
    audio_bytes,
    texto,
    musica_bytes=None,
    volume_musica=0.15,
    estilo="Dinâmico"
):

    if not imagens:
        raise ValueError("Envie pelo menos uma imagem.")

    if not audio_bytes:
        raise ValueError("Gere a narração primeiro.")

    clips = []
    legendas_clips = []
    audio = None
    musica = None
    video = None
    video_final = None

    with tempfile.TemporaryDirectory() as pasta:

        caminhos = []

        # Preparar imagens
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

            foto.save(
                caminho,
                quality=90
            )

            caminhos.append(caminho)

        # Salvar narração
        caminho_audio = os.path.join(
            pasta,
            "narracao.mp3"
        )

        with open(caminho_audio, "wb") as arquivo:
            arquivo.write(audio_bytes)

        audio = AudioFileClip(caminho_audio)

        duracao_total = audio.duration

        duracao_cena = duracao_total / len(caminhos)

        # Criar cenas
        for caminho in caminhos:

            clip = ImageClip(caminho).with_duration(
                duracao_cena
            )

            if estilo == "Dinâmico":
                clip = clip.with_effects([
                    vfx.FadeIn(0.35)
                ])

            elif estilo == "Suave":
                clip = clip.with_effects([
                    vfx.FadeIn(0.7)
                ])

            clips.append(clip)

        video_base = concatenate_videoclips(
            clips,
            method="compose"
        )

        # Criar legendas sincronizadas aproximadamente
        blocos = dividir_legendas(
            texto,
            duracao_total
        )

        for bloco in blocos:

            imagem_legenda = criar_legenda(
                bloco["texto"]
            )

            legenda = (
                ImageClip(imagem_legenda)
                .with_duration(bloco["duracao"])
                .with_start(bloco["inicio"])
                .with_position(("center", 1450))
            )

            legendas_clips.append(legenda)

        # Compor vídeo e legendas
        video = CompositeVideoClip(
            [video_base] + legendas_clips,
            size=(1080, 1920)
        )

        # Áudio principal
        faixas_audio = [audio]

        # Música de fundo opcional
        if musica_bytes:

            caminho_musica = os.path.join(
                pasta,
                "musica.mp3"
            )

            with open(caminho_musica, "wb") as arquivo:
                arquivo.write(musica_bytes)

            musica = AudioFileClip(caminho_musica)

            if musica.duration > duracao_total:
                musica = musica.subclipped(
                    0,
                    duracao_total
                )

            musica = musica.with_volume_scaled(
                volume_musica
            )

            faixas_audio.append(musica)

        audio_final = CompositeAudioClip(
            faixas_audio
        )

        video_final = video.with_audio(
            audio_final
        )

        caminho_video = os.path.join(
            pasta,
            "video_final.mp4"
        )

        video_final.write_videofile(
            caminho_video,
            fps=24,
            codec="libx264",
            audio_codec="aac",
            logger=None
        )

        with open(caminho_video, "rb") as arquivo:
            resultado = arquivo.read()

        # Fechar arquivos
        video_final.close()
        video.close()
        audio.close()

        if musica:
            musica.close()

        for clip in clips:
            clip.close()

        for clip in legendas_clips:
            clip.close()

        video_base.close()

        return resultado


# ==========================================
# MENU LATERAL
# ==========================================

st.sidebar.title("🤖 UGC MONEY AGENT")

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


# ==========================================
# PAINEL INICIAL
# ==========================================

if pagina == "Painel inicial":

    st.header("🚀 Seu estúdio de criação UGC")

    st.write(
        "Crie roteiros, narrações e vídeos verticais "
        "para divulgar produtos."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Versão", "3.0")
    col2.metric("Formato", "9:16")
    col3.metric("Exportação", "MP4")

    st.info(
        "Comece criando um roteiro ou entre diretamente "
        "na área de criação de vídeos."
    )


# ==========================================
# ENCONTRAR PRODUTOS
# ==========================================

elif pagina == "Encontrar produtos":

    st.header("🔎 Encontrar ideias de produtos")

    categoria = st.text_input(
        "Qual categoria deseja explorar?",
        placeholder="Ex.: acessórios para celular"
    )

    publico = st.text_input(
        "Público-alvo",
        "Pessoas que gostam de tecnologia"
    )

    if st.button("💡 Encontrar ideias"):

        if categoria:

            prompt = f"""
            Sugira 10 ideias de produtos para vídeos UGC.

            Categoria: {categoria}
            Público: {publico}

            Para cada produto informe:
            - Nome ou tipo de produto.
            - Problema que resolve.
            - Público interessado.
            - Ideia de vídeo para divulgar.
            - Gancho para chamar atenção.

            Não invente preços, avaliações ou dados de vendas.
            """

            with st.spinner("Pesquisando ideias..."):

                resultado = gerar_ia(prompt)

            st.markdown(resultado)

        else:
            st.warning("Digite uma categoria.")


# ==========================================
# CRIAR VÍDEOS UGC
# ==========================================

elif pagina == "Criar vídeos UGC":

    st.header("🎬 Criador de vídeos UGC 3.0")

    produto = st.text_input(
        "Nome do produto",
        placeholder="Ex.: Cabo USB Tipo C"
    )

    descricao = st.text_area(
        "Descrição do produto",
        placeholder="Descreva as características conhecidas do produto."
    )

    publico = st.text_input(
        "Público-alvo",
        "Pessoas que procuram praticidade"
    )

    estilo_roteiro = st.selectbox(
        "Estilo do anúncio",
        [
            "Demonstração",
            "Anúncio comercial",
            "Curiosidade",
            "Problema e solução",
            "Storytelling"
        ]
    )

    duracao = st.selectbox(
        "Duração do vídeo",
        ["15 segundos", "30 segundos", "60 segundos"]
    )

    voz = st.selectbox(
        "Voz da narração",
        ["Masculina", "Feminina"]
    )

    st.divider()

    st.subheader("📸 Imagens do produto")

    imagens = st.file_uploader(
        "Envie de 3 a 5 imagens do produto",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True
    )

    if imagens:

        colunas = st.columns(min(len(imagens), 5))

        for i, imagem in enumerate(imagens[:5]):

            with colunas[i]:
                st.image(
                    imagem,
                    caption=f"Imagem {i + 1}",
                    use_container_width=True
                )

    st.divider()

    if st.button("✨ GERAR PROJETO UGC", type="primary"):

        if not produto:
            st.warning("Digite o nome do produto.")

        else:

            prompt = f"""
            Você é um especialista em marketing UGC e anúncios
            para TikTok Shop.

            Crie um roteiro de vídeo de {duracao}.

            Produto: {produto}
            Descrição: {descricao}
            Público: {publico}
            Estilo: {estilo_roteiro}

            Organize em:

            1. GANCHO INICIAL
            2. CENA A CENA
            3. NARRAÇÃO COMPLETA
            4. TEXTOS NA TELA
            5. SUGESTÕES VISUAIS
            6. CHAMADA PARA AÇÃO

            Regras:
            - Linguagem natural e persuasiva.
            - Não invente testes ou experiências pessoais.
            - Não invente avaliações de clientes.
            - Não invente benefícios ou especificações.
            - Utilize somente informações fornecidas.
            - Se faltar informação, não faça afirmações
              específicas sobre o produto.
            """

            with st.spinner("A inteligência artificial está trabalhando..."):

                projeto = gerar_ia(prompt)

            st.session_state["projeto_video"] = projeto
            st.session_state["ultimo_roteiro"] = projeto

            prompt_narracao = f"""
            Extraia somente o texto que será falado
            pelo narrador neste roteiro:

            {projeto}

            Não inclua títulos, indicações de cena,
            instruções ou comentários.
            """

            with st.spinner("Preparando a narração..."):

                narracao = gerar_ia(prompt_narracao)

            st.session_state["texto_narracao"] = narracao
            st.session_state["audio_narracao"] = None
            st.session_state["video_final"] = None

            st.success("Projeto criado!")

    # Mostrar projeto
    if st.session_state["projeto_video"]:

        st.subheader("📝 Seu roteiro")

        st.markdown(
            st.session_state["projeto_video"]
        )

        st.divider()

        st.subheader("🎙️ Texto da narração")

        texto_narracao = st.text_area(
            "Edite o texto se desejar:",
            value=st.session_state["texto_narracao"] or "",
            height=180,
            key="editor_narracao"
        )

        st.session_state["texto_narracao"] = texto_narracao

        if st.button("🔊 GERAR ÁUDIO"):

            if texto_narracao.strip():

                with st.spinner("Gerando narração..."):

                    try:
                        audio = gerar_audio(
                            texto_narracao,
                            voz
                        )

                        st.session_state["audio_narracao"] = audio
                        st.session_state["video_final"] = None

                        st.success("Narração criada!")

                    except Exception as erro:
                        st.error(f"Erro ao gerar áudio: {erro}")

            else:
                st.warning("Digite o texto da narração.")

        if st.session_state["audio_narracao"]:

            st.subheader("🎧 Prévia da narração")

            st.audio(
                st.session_state["audio_narracao"],
                format="audio/mp3"
            )

            st.download_button(
                "⬇️ Baixar narração MP3",
                data=st.session_state["audio_narracao"],
                file_name="narracao_ugc.mp3",
                mime="audio/mpeg"
            )

        st.divider()

        st.subheader("🎵 Música de fundo")

        musica = st.file_uploader(
            "Envie uma música opcional",
            type=["mp3", "wav", "m4a"],
            key="arquivo_musica"
        )

        volume = st.slider(
            "Volume da música",
            min_value=0.0,
            max_value=0.5,
            value=0.15,
            step=0.05
        )

        estilo_video = st.selectbox(
            "Estilo das transições",
            [
                "Dinâmico",
                "Suave",
                "Simples"
            ]
        )

        st.caption(
            "As legendas serão criadas automaticamente "
            "com base no texto da narração. A sincronização "
            "é aproximada."
        )

        if st.button("🎬 GERAR VÍDEO MP4", type="primary"):

            if not imagens:
                st.warning("Envie imagens do produto.")

            elif not st.session_state["audio_narracao"]:
                st.warning("Gere a narração primeiro.")

            else:

                try:

                    with st.spinner(
                        "Montando seu vídeo com legendas e áudio..."
                    ):

                        video = criar_video(
                            imagens=imagens[:5],
                            audio_bytes=st.session_state["audio_narracao"],
                            texto=st.session_state["texto_narracao"],
                            musica_bytes=musica.getvalue() if musica else None,
                            volume_musica=volume,
                            estilo=estilo_video
                        )

                    st.session_state["video_final"] = video

                    st.success("Vídeo criado com sucesso!")

                except Exception as erro:
                    st.error(f"Erro ao criar vídeo: {erro}")

        if st.session_state["video_final"]:

            st.divider()

            st.subheader("🎥 Prévia do vídeo")

            st.video(
                st.session_state["video_final"]
            )

            st.download_button(
                "⬇️ BAIXAR VÍDEO MP4",
                data=st.session_state["video_final"],
                file_name="ugc_money_agent.mp4",
                mime="video/mp4",
                type="primary"
            )


# ==========================================
# GERAR ROTEIROS
# ==========================================

elif pagina == "Gerar roteiros":

    st.header("✍️ Gerador inteligente de roteiros")

    produto = st.text_input(
        "Qual produto deseja vender?"
    )

    publico = st.text_input(
        "Público-alvo",
        "Pessoas que procuram praticidade"
    )

    duracao = st.selectbox(
        "Duração",
        ["15 segundos", "30 segundos", "60 segundos"]
    )

    estilo = st.selectbox(
        "Estilo",
        [
            "Persuasivo",
            "Curioso",
            "Problema e solução",
            "Storytelling",
            "Anúncio comercial"
        ]
    )

    if st.button("✍️ GERAR ROTEIRO"):

        if produto:

            prompt = f"""
            Crie um roteiro UGC para divulgar:

            Produto: {produto}
            Público: {publico}
            Duração: {duracao}
            Estilo: {estilo}

            Inclua:
            - Gancho.
            - Desenvolvimento.
            - Sugestões de cenas.
            - Narração.
            - Chamada para ação.

            Não invente características, resultados,
            depoimentos ou experiências com o produto.
            """

            with st.spinner("Criando roteiro..."):

                roteiro = gerar_ia(prompt)

            st.session_state["ultimo_roteiro"] = roteiro

        else:
            st.warning("Digite o nome do produto.")

    if st.session_state["ultimo_roteiro"]:

        st.markdown(
            st.session_state["ultimo_roteiro"]
        )

        st.download_button(
            "⬇️ Baixar roteiro",
            data=st.session_state["ultimo_roteiro"],
            file_name="roteiro_ugc.txt",
            mime="text/plain"
        )


# ==========================================
# MEUS PROJETOS
# ==========================================

elif pagina == "Meus projetos":

    st.header("📁 Meus projetos")

    if st.session_state["projeto_video"]:

        st.subheader("Último projeto UGC")

        st.markdown(
            st.session_state["projeto_video"]
        )

    else:

        st.info("Você ainda não criou um projeto nesta sessão.")

    if st.session_state["ultimo_roteiro"]:

        st.divider()

        st.subheader("Último roteiro")

        st.markdown(
            st.session_state["ultimo_roteiro"]
        )

    if st.session_state["audio_narracao"]:

        st.divider()

        st.subheader("Última narração")

        st.audio(
            st.session_state["audio_narracao"],
            format="audio/mp3"
        )

    if st.session_state["video_final"]:

        st.divider()

        st.subheader("Último vídeo")

        st.video(
            st.session_state["video_final"]
        )

        st.download_button(
            "⬇️ Baixar último vídeo",
            data=st.session_state["video_final"],
            file_name="ultimo_video_ugc.mp4",
            mime="video/mp4"
        )
