
import streamlit as st
import asyncio
import edge_tts
import tempfile
import os
import textwrap
import json
from datetime import date
import numpy as np

from google import genai
from PIL import Image, ImageOps, ImageDraw, ImageFont
from moviepy import (
    ImageClip,
    VideoClip,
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

st.title("🎬 UGC MONEY AGENT 4.0")
st.caption("Agente de oportunidades, produtos e vídeos UGC.")

for chave in [
    "projeto_video",
    "texto_narracao",
    "audio_narracao",
    "video_final",
    "ultimo_roteiro",
    "produtos_foco",
    "pesquisa_produtos",
    "plano_diario",
]:
    if chave not in st.session_state:
        st.session_state[chave] = [] if chave == "produtos_foco" else None


# ==========================================
# INTELIGÊNCIA ARTIFICIAL
# ==========================================

def gerar_ia(prompt):
    try:
        cliente = genai.Client(
            api_key=st.secrets["GEMINI_API_KEY"]
        )

        resposta = cliente.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        return resposta.text

    except Exception as erro:
        return f"ERRO AO GERAR CONTEÚDO: {erro}"



# ==========================================
# AGENTE DE PRODUTOS - MODO GRATUITO
# ==========================================

def gerar_ideias_produtos(prompt):
    """
    Usa somente a geração normal do Gemini.
    Não ativa Google Search Grounding nem serviços pagos de pesquisa.
    As ideias são hipóteses, não dados de vendas em tempo real.
    """
    return gerar_ia(prompt)


def analisar_produtos_informados(prompt):
    """
    Analisa dados fornecidos pelo usuário sem inventar métricas ausentes.
    """
    return gerar_ia(prompt)


# ==========================================
# NARRAÇÃO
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
# FONTES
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
# LEGENDAS
# ==========================================

def criar_legenda(texto, estilo="TikTok", tamanho=76):

    largura = 1080
    altura = 300

    imagem = Image.new(
        "RGBA",
        (largura, altura),
        (0, 0, 0, 0)
    )

    desenho = ImageDraw.Draw(imagem)
    fonte = carregar_fonte(tamanho)

    palavras = texto.split()

    palavras_destaque = [
        "você", "agora", "mais", "novo", "nova",
        "prático", "prática", "fácil", "melhor",
        "confira", "descubra", "liberdade",
        "oferta", "ideal", "incrível", "produto",
        "economize", "aproveite", "rápido",
        "simples", "perfeito", "perfeita"
    ]

    destaque = None

    if estilo == "TikTok":
        for palavra in palavras:
            limpa = palavra.lower().strip(".,!?;:")
            if limpa in palavras_destaque:
                destaque = palavra
                break

        if destaque is None and palavras:
            destaque = palavras[-1]

    linhas = []
    linha_atual = []

    for palavra in palavras:

        teste = " ".join(linha_atual + [palavra])

        caixa = desenho.textbbox(
            (0, 0),
            teste,
            font=fonte,
            stroke_width=3
        )

        largura_teste = caixa[2] - caixa[0]

        if largura_teste > 1000 and linha_atual:
            linhas.append(linha_atual)
            linha_atual = [palavra]
        else:
            linha_atual.append(palavra)

    if linha_atual:
        linhas.append(linha_atual)

    linhas = linhas[:2]

    altura_linha = tamanho + 28
    altura_total = len(linhas) * altura_linha
    y = (altura - altura_total) // 2

    for linha in linhas:

        medidas = []
        largura_total = 0

        for palavra in linha:

            caixa = desenho.textbbox(
                (0, 0),
                palavra + " ",
                font=fonte,
                stroke_width=3
            )

            largura_palavra = caixa[2] - caixa[0]

            medidas.append((palavra, largura_palavra))
            largura_total += largura_palavra

        x = (largura - largura_total) // 2

        for palavra, largura_palavra in medidas:

            cor = "white"

            if estilo == "TikTok" and palavra == destaque:
                cor = "#FFD400"

            desenho.text(
                (x, y),
                palavra + " ",
                font=fonte,
                fill=cor,
                stroke_width=4,
                stroke_fill="#111111"
            )

            x += largura_palavra

        y += altura_linha

    return np.array(imagem)


# ==========================================
# TEXTO DE IMPACTO
# ==========================================

def criar_texto_impacto(texto):

    imagem = Image.new(
        "RGBA",
        (1080, 400),
        (0, 0, 0, 0)
    )

    desenho = ImageDraw.Draw(imagem)
    fonte = carregar_fonte(82)

    linhas = textwrap.wrap(texto.upper(), width=20)[:2]

    alturas = []

    for linha in linhas:
        caixa = desenho.textbbox(
            (0, 0),
            linha,
            font=fonte,
            stroke_width=5
        )
        alturas.append(caixa[3] - caixa[1])

    y = (400 - sum(alturas) - (len(linhas) - 1) * 15) // 2

    for linha, altura in zip(linhas, alturas):

        caixa = desenho.textbbox(
            (0, 0),
            linha,
            font=fonte,
            stroke_width=5
        )

        largura_texto = caixa[2] - caixa[0]
        x = (1080 - largura_texto) // 2

        desenho.text(
            (x, y),
            linha,
            font=fonte,
            fill="#FFD400",
            stroke_width=5,
            stroke_fill="#111111"
        )

        y += altura + 15

    return np.array(imagem)


# ==========================================
# DIVIDIR TEXTO EM LEGENDAS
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
# CRIAR CENA COM ZOOM
# ==========================================

def criar_cena(caminho, duracao, intensidade):

    imagem = Image.open(caminho).convert("RGB")
    imagem = ImageOps.fit(imagem, (1080, 1920))

    zoom_maximo = intensidade / 100

    def gerar_frame(t):

        progresso = t / max(duracao, 0.01)

        escala = 1 + zoom_maximo * progresso

        largura_corte = int(1080 / escala)
        altura_corte = int(1920 / escala)

        esquerda = (1080 - largura_corte) // 2
        topo = (1920 - altura_corte) // 2

        quadro = imagem.crop((
            esquerda,
            topo,
            esquerda + largura_corte,
            topo + altura_corte
        ))

        quadro = quadro.resize(
            (1080, 1920),
            Image.Resampling.LANCZOS
        )

        return np.array(quadro)

    return VideoClip(
        frame_function=gerar_frame,
        duration=duracao
    )


# ==========================================
# GERAR VÍDEO COMPLETO
# ==========================================

def criar_video(
    imagens,
    audio_bytes,
    texto,
    musica_bytes=None,
    volume_musica=0.15,
    estilo_video="Dinâmico",
    estilo_legenda="TikTok",
    tamanho_legenda=76,
    posicao_legenda="Inferior",
    intensidade=6,
    texto_final="CONFIRA AGORA"
):

    if not imagens:
        raise ValueError("Envie pelo menos uma imagem.")

    if not audio_bytes:
        raise ValueError("Gere a narração primeiro.")

    clips = []
    legendas_clips = []
    audio = None
    musica = None
    video_base = None
    video = None
    audio_final = None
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

            foto.save(caminho, quality=90)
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

        # Criar cenas com zoom
        for caminho in caminhos:

            if estilo_video == "Simples":
                imagem = ImageClip(caminho).with_duration(
                    duracao_cena
                )
                clips.append(imagem)

            else:
                cena = criar_cena(
                    caminho,
                    duracao_cena,
                    intensidade
                )

                if estilo_video == "Dinâmico":
                    cena = cena.with_effects([
                        vfx.FadeIn(0.35)
                    ])

                elif estilo_video == "Suave":
                    cena = cena.with_effects([
                        vfx.FadeIn(0.7)
                    ])

                clips.append(cena)

        video_base = concatenate_videoclips(
            clips,
            method="compose"
        )

        # Posição das legendas
        posicoes = {
            "Superior": 350,
            "Centro": 800,
            "Inferior": 1380
        }

        posicao_y = posicoes[posicao_legenda]

        blocos = dividir_legendas(
            texto,
            duracao_total
        )

        for bloco in blocos:

            imagem_legenda = criar_legenda(
                bloco["texto"],
                estilo_legenda,
                tamanho_legenda
            )

            legenda = (
                ImageClip(imagem_legenda)
                .with_duration(bloco["duracao"])
                .with_start(bloco["inicio"])
                .with_position(("center", posicao_y))
            )

            legendas_clips.append(legenda)

        camadas = [video_base] + legendas_clips

        # Texto de impacto no encerramento
        if texto_final.strip():

            imagem_final = criar_texto_impacto(
                texto_final
            )

            duracao_chamada = min(2.5, duracao_total)

            chamada = (
                ImageClip(imagem_final)
                .with_duration(duracao_chamada)
                .with_start(duracao_total - duracao_chamada)
                .with_position(("center", 760))
                .with_effects([vfx.FadeIn(0.4)])
            )

            legendas_clips.append(chamada)
            camadas.append(chamada)

        video = CompositeVideoClip(
            camadas,
            size=(1080, 1920)
        )

        # Áudio
        faixas_audio = [audio]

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

        video_final = video.with_audio(audio_final)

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

        # Fechar recursos
        video_final.close()
        video.close()
        video_base.close()
        audio_final.close()
        audio.close()

        if musica:
            musica.close()

        for clip in clips:
            clip.close()

        for clip in legendas_clips:
            clip.close()

        return resultado


# ==========================================
# MENU
# ==========================================

st.sidebar.title("🤖 UGC MONEY AGENT")

pagina = st.sidebar.radio(
    "MENU",
    [
        "Painel inicial",
        "Encontrar produtos",
        "Agente de produtos",
        "Plano diário",
        "Criar vídeos UGC",
        "Gerar roteiros",
        "Meus projetos"
    ]
)


# ==========================================
# AGENTE DE PRODUTOS - PESQUISA E VITRINE
# ==========================================

if pagina == "Agente de produtos":

    st.header("🕵️ Agente de produtos")
    st.write(
        "Gere ideias de produtos, avalie candidatos que você encontrou na TikTok Shop "
        "e escolha até 3 para concentrar sua produção de conteúdo."
    )

    st.info(
        "MODO GRATUITO: esta versão não faz busca ao vivo nem acessa o catálogo interno "
        "da TikTok Shop. A IA gera hipóteses de produtos e analisa informações que você "
        "fornecer. Confirme procura, preço, comissão, avaliações, estoque e disponibilidade "
        "diretamente no TikTok Shop antes de escolher. Não serão inventados números de vendas."
    )

    with st.container(border=True):
        st.subheader("1. Gerar ideias para investigar")

        categoria_pesquisa = st.text_input(
            "Categoria ou tipo de produto",
            value="acessórios para celular e gadgets úteis",
            key="categoria_pesquisa_4"
        )

        publico_pesquisa = st.text_input(
            "Público que você quer alcançar",
            value="Pessoas interessadas em tecnologia, praticidade e custo-benefício",
            key="publico_pesquisa_4"
        )

        faixa_preco = st.selectbox(
            "Faixa de preço desejada",
            [
                "Qualquer faixa",
                "Até R$ 30",
                "R$ 30 a R$ 80",
                "R$ 80 a R$ 150",
                "Acima de R$ 150"
            ],
            key="faixa_preco_4"
        )

        quantidade = st.selectbox(
            "Quantidade de oportunidades para analisar",
            [5, 8, 10],
            index=1,
            key="quantidade_produtos_4"
        )

        if st.button("💡 GERAR IDEIAS DE PRODUTOS", type="primary", use_container_width=True):
            if not categoria_pesquisa.strip():
                st.warning("Digite uma categoria para pesquisar.")
            else:
                prompt_pesquisa = f"""
Você é um estrategista de produtos para afiliados de e-commerce no Brasil.
Gere {quantidade} HIPÓTESES de tipos de produtos para o usuário investigar manualmente
na TikTok Shop Brasil. Você NÃO está fazendo pesquisa ao vivo e NÃO tem acesso ao catálogo,
ao painel de afiliados ou a dados atuais de vendas.

Categoria: {categoria_pesquisa}
Público: {publico_pesquisa}
Faixa de preço desejada: {faixa_preco}

Regras obrigatórias:
- Identifique toda sugestão como HIPÓTESE A VALIDAR.
- Não invente volume de vendas, comissão, preço, avaliação, estoque ou tendência.
- Não diga que um produto está em alta ou é campeão de vendas.
- Priorize itens com demonstração visual simples, utilidade fácil de explicar
  e possibilidade de criar vários vídeos diferentes.
- Considere concorrência provável, fragilidade, devolução e alegações difíceis de comprovar.
- Não crie links ou fontes fictícias.

Para cada oportunidade, apresente:
1. Tipo de produto e por que vale investigar.
2. Público provável.
3. Faixa de preço: "precisa verificar no TikTok Shop".
4. Comissão: "precisa verificar no TikTok Shop".
5. Sinais que o usuário deve conferir na plataforma para validar procura.
6. Facilidade de criar vídeos e justificativa.
7. Três ideias de vídeos.
8. Riscos e pontos a verificar antes de colocar na vitrine.

Finalize sugerindo 3 hipóteses para o usuário pesquisar primeiro, sem prometer vendas.
Responda em português brasileiro, com tópicos objetivos.
"""
                with st.spinner("A IA está analisando oportunidades possíveis..."):
                    resultado_pesquisa = gerar_ideias_produtos(prompt_pesquisa)

                st.session_state["pesquisa_produtos"] = resultado_pesquisa

        if st.session_state.get("pesquisa_produtos"):
            st.divider()
            st.subheader("2. Ideias geradas para você validar")
            st.markdown(st.session_state["pesquisa_produtos"])
            st.download_button(
                "⬇️ Baixar pesquisa",
                data=st.session_state["pesquisa_produtos"],
                file_name="ideias_produtos_ugc.txt",
                mime="text/plain"
            )

    with st.container(border=True):
        st.subheader("2. Avaliar produtos que você encontrou na TikTok Shop")
        st.caption(
            "Cole os produtos e os dados que aparecem para você na plataforma. "
            "A IA compara os candidatos usando somente as informações fornecidas."
        )
        candidatos_informados = st.text_area(
            "Produtos e dados observados",
            placeholder=(
                "Produto 1: nome, preço, comissão, avaliações, vendas exibidas, "
                "link e observações.\n"
                "Produto 2: ...\n"
                "Produto 3: ..."
            ),
            height=180,
            key="candidatos_informados_4"
        )

        if st.button("📊 COMPARAR E RANQUEAR PRODUTOS"):
            if not candidatos_informados.strip():
                st.warning("Cole pelo menos um produto e os dados disponíveis.")
            else:
                prompt_analise = f"""
Você é um analista de produtos para afiliados da TikTok Shop Brasil.
Compare os candidatos abaixo usando APENAS os dados que o usuário forneceu.

DADOS DOS CANDIDATOS:
{candidatos_informados}

Entregue:
- Uma tabela comparativa.
- Pontos fortes e fracos de cada candidato.
- Quais dados estão faltando.
- Riscos e sinais de alerta.
- Um ranking provisório de até 3 produtos para testar.
- Uma justificativa clara para o ranking.

Regras:
- Não complete dados ausentes com suposições.
- Não invente vendas, comissões, avaliações, preços ou disponibilidade.
- Se os dados não forem comparáveis, diga isso.
- Explique que ranking não é garantia de vendas.
- Dê preferência a produto com comissão razoável, boa avaliação, procura demonstrada,
  preço coerente, baixa dificuldade de demonstração e material visual disponível,
  mas só use esses critérios quando os dados correspondentes estiverem presentes.
Responda em português brasileiro.
"""
                with st.spinner("Comparando os produtos informados..."):
                    analise = analisar_produtos_informados(prompt_analise)
                st.session_state["analise_candidatos"] = analise

        if st.session_state.get("analise_candidatos"):
            st.markdown(st.session_state["analise_candidatos"])
            st.download_button(
                "⬇️ Baixar comparação",
                data=st.session_state["analise_candidatos"],
                file_name="comparacao_produtos_ugc.txt",
                mime="text/plain"
            )

    with st.container(border=True):
        st.subheader("3. Cadastrar os produtos escolhidos para sua vitrine")
        st.caption(
            "Depois de conferir cada produto dentro da TikTok Shop, cadastre aqui "
            "os até 3 produtos que você decidiu priorizar."
        )

        nomes_existentes = [p.get("nome", "") for p in st.session_state["produtos_foco"]]
        st.write(f"Produtos no seu foco: **{len(nomes_existentes)}/3**")

        with st.form("form_produto_foco_4"):
            nome_produto = st.text_input("Nome do produto")
            categoria_produto = st.text_input("Categoria", placeholder="Ex.: tecnologia")
            descricao_produto = st.text_area(
                "Características confirmadas do produto",
                placeholder="Informe apenas características que aparecem na página oficial do produto."
            )
            preco_produto = st.text_input("Preço verificado (opcional)", placeholder="Ex.: R$ 49,90")
            comissao_produto = st.text_input("Comissão verificada (opcional)", placeholder="Ex.: 12%")
            link_produto = st.text_input("Link do produto na TikTok Shop (opcional)")
            enviar_produto = st.form_submit_button("➕ ADICIONAR AO FOCO")

        if enviar_produto:
            if not nome_produto.strip():
                st.warning("Informe o nome do produto.")
            elif len(st.session_state["produtos_foco"]) >= 3:
                st.warning("Seu foco está limitado a 3 produtos. Remova um antes de adicionar outro.")
            elif nome_produto.strip().lower() in [
                n.lower() for n in nomes_existentes
            ]:
                st.warning("Esse produto já está cadastrado.")
            else:
                st.session_state["produtos_foco"].append({
                    "nome": nome_produto.strip(),
                    "categoria": categoria_produto.strip(),
                    "descricao": descricao_produto.strip(),
                    "preco": preco_produto.strip(),
                    "comissao": comissao_produto.strip(),
                    "link": link_produto.strip(),
                    "data_adicao": str(date.today())
                })
                st.success(f"{nome_produto} foi adicionado ao seu foco!")
                st.rerun()

        if st.session_state["produtos_foco"]:
            st.divider()
            for indice, produto_foco in enumerate(st.session_state["produtos_foco"]):
                with st.expander(f"⭐ {produto_foco['nome']}", expanded=True):
                    st.write(f"Categoria: {produto_foco.get('categoria') or 'Não informada'}")
                    st.write(f"Descrição: {produto_foco.get('descricao') or 'Não informada'}")
                    st.write(f"Preço verificado: {produto_foco.get('preco') or 'Não informado'}")
                    st.write(f"Comissão verificada: {produto_foco.get('comissao') or 'Não informada'}")
                    if produto_foco.get("link"):
                        st.markdown(f"[Abrir produto]({produto_foco['link']})")
                    if st.button("🗑️ Remover produto", key=f"remover_produto_{indice}"):
                        st.session_state["produtos_foco"].pop(indice)
                        st.rerun()

            arquivo_produtos = json.dumps(
                st.session_state["produtos_foco"],
                ensure_ascii=False,
                indent=2
            )
            st.download_button(
                "⬇️ SALVAR MEUS PRODUTOS (JSON)",
                data=arquivo_produtos,
                file_name="meus_produtos_ugc.json",
                mime="application/json"
            )

        arquivo_importado = st.file_uploader(
            "Ou recuperar produtos de um arquivo JSON salvo anteriormente",
            type=["json"],
            key="importar_produtos_json_4"
        )

        if arquivo_importado is not None:
            if st.button("📥 IMPORTAR PRODUTOS SALVOS"):
                try:
                    dados_importados = json.load(arquivo_importado)
                    if not isinstance(dados_importados, list):
                        raise ValueError("O arquivo precisa conter uma lista de produtos.")
                    if len(dados_importados) > 3:
                        raise ValueError("O arquivo contém mais de 3 produtos.")
                    st.session_state["produtos_foco"] = dados_importados
                    st.success("Produtos recuperados!")
                    st.rerun()
                except Exception as erro:
                    st.error(f"Não foi possível importar: {erro}")


# ==========================================
# PLANO DIÁRIO DE CONTEÚDO
# ==========================================

elif pagina == "Plano diário":

    st.header("📅 Plano diário de vídeos")
    st.write(
        "O agente cria um calendário de conteúdo para os produtos que você "
        "escolheu priorizar na vitrine."
    )

    produtos_salvos = st.session_state.get("produtos_foco", [])

    if not produtos_salvos:
        st.warning(
            "Você ainda não cadastrou produtos. Vá em **Agente de produtos**, "
            "pesquise oportunidades e adicione até 3 produtos ao seu foco."
        )
    else:
        st.subheader("Produtos que serão trabalhados")
        for produto_foco in produtos_salvos:
            st.markdown(f"- **{produto_foco['nome']}**")

        quantidade_dias = st.selectbox(
            "Quantos dias de conteúdo deseja preparar?",
            [3, 7, 14],
            index=1
        )

        videos_por_dia = st.selectbox(
            "Quantos vídeos por dia?",
            [1, 2, 3],
            index=1
        )

        objetivo_conteudo = st.selectbox(
            "Objetivo principal",
            [
                "Gerar cliques no produto",
                "Mostrar utilidade e despertar interesse",
                "Responder dúvidas e objeções",
                "Variar os formatos para descobrir o que funciona"
            ]
        )

        if st.button("🚀 CRIAR MEU PLANO DE CONTEÚDO", type="primary"):
            lista_produtos = json.dumps(produtos_salvos, ensure_ascii=False, indent=2)

            prompt_plano = f"""
Você é estrategista de conteúdo UGC para TikTok Shop Brasil.
Crie um calendário prático de {quantidade_dias} dias, com {videos_por_dia} vídeo(s)
por dia, usando SOMENTE os produtos fornecidos abaixo.

PRODUTOS ESCOLHIDOS:
{lista_produtos}

OBJETIVO:
{objetivo_conteudo}

Para cada vídeo, entregue:
- Dia e número do vídeo.
- Produto foco.
- Ângulo/ideia diferente dos outros vídeos.
- Gancho inicial de até 3 segundos.
- Roteiro falado completo, adequado a vídeo de 20 a 35 segundos.
- Lista de cenas/imagens necessárias.
- Texto curto na tela.
- Chamada para ação sem prometer resultados.
- Legenda para a publicação.
- Hashtags relevantes, sem exagerar.

REGRAS:
- Não invente testes, experiências pessoais, avaliações, depoimentos, resultados,
  descontos, escassez, estoque ou benefícios não confirmados.
- Use somente as características descritas no cadastro. Se não houver descrição,
  crie um roteiro baseado em apresentação visual do produto, sem afirmar benefícios específicos.
- Varie ganchos e formatos ao longo dos dias.
- Reaproveite cada produto de formas diferentes, sem publicar o mesmo roteiro repetidamente.
- Sugira gravação com imagens/vídeos reais do produto, material autorizado do vendedor
  ou demonstrações verdadeiras. Não apresente imagens genéricas como se fossem prova de teste.
- Organize o conteúdo para que seja possível produzir os vídeos em lote.
- Não prometa vendas nem viralização.
Responda em português brasileiro, de forma organizada e pronta para executar.
"""
            with st.spinner("Montando seu calendário e os roteiros..."):
                plano = gerar_plano_com_ia(prompt_plano)

            if plano and not plano.startswith("ERRO AO GERAR CONTEÚDO:"):
                st.session_state["plano_diario"] = plano
                st.success("Seu plano de conteúdo está pronto!")
            else:
                st.error(plano or "Não foi possível gerar o plano.")

        if st.session_state.get("plano_diario"):
            st.divider()
            st.subheader("Seu calendário de conteúdo")
            st.markdown(st.session_state["plano_diario"])
            st.download_button(
                "⬇️ BAIXAR PLANO DE CONTEÚDO",
                data=st.session_state["plano_diario"],
                file_name="plano_diario_ugc.txt",
                mime="text/plain"
            )

    st.info(
        "Para transformar cada roteiro em MP4, use a área **Criar vídeos UGC**. "
        "Você ainda precisará fornecer imagens ou vídeos reais/autorizados do produto "
        "e conferir o material antes de publicar."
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

    col1.metric("Versão", "4.0")
    col2.metric("Formato", "9:16")
    col3.metric("Exportação", "MP4")

    st.info(
        "Use Agente de produtos para organizar sua vitrine e Plano diário para preparar os próximos conteúdos."
    )


# ==========================================
# ENCONTRAR PRODUTOS
# ==========================================

elif pagina == "Encontrar produtos":

    st.header("🔎 Ideias rápidas de produtos")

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
            - Ideia de vídeo.
            - Gancho para chamar atenção.

            Não invente preços, avaliações ou vendas.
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

    st.header("🎬 Criador de vídeos UGC 4.0")

    produto = st.text_input(
        "Nome do produto",
        placeholder="Ex.: Cabo USB Tipo C"
    )

    descricao = st.text_area(
        "Descrição do produto",
        placeholder="Descreva as características conhecidas."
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
        "Envie de 3 a 5 imagens",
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
            Você é um especialista em marketing UGC.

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

            Use linguagem natural e persuasiva.
            Não invente testes, depoimentos, benefícios
            ou características não fornecidas.
            """

            with st.spinner("A inteligência artificial está trabalhando..."):

                projeto = gerar_ia(prompt)

            st.session_state["projeto_video"] = projeto
            st.session_state["ultimo_roteiro"] = projeto

            prompt_narracao = f"""
            Extraia somente o texto falado pelo narrador:

            {projeto}

            Não inclua títulos, instruções ou comentários.
            """

            with st.spinner("Preparando narração..."):

                narracao = gerar_ia(prompt_narracao)

            st.session_state["texto_narracao"] = narracao
            st.session_state["audio_narracao"] = None
            st.session_state["video_final"] = None

            st.success("Projeto criado!")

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

        st.subheader("🎨 Personalização do vídeo")

        estilo_legenda = st.selectbox(
            "Estilo das legendas",
            ["TikTok", "Comercial"]
        )

        tamanho_legenda = st.slider(
            "Tamanho das letras",
            48,
            100,
            76,
            4
        )

        posicao_legenda = st.selectbox(
            "Posição das legendas",
            ["Inferior", "Centro", "Superior"]
        )

        estilo_video = st.selectbox(
            "Transições das imagens",
            ["Dinâmico", "Suave", "Simples"]
        )

        intensidade = st.slider(
            "Intensidade do zoom",
            min_value=0,
            max_value=15,
            value=6,
            step=1,
            help="0 desativa o zoom. 15 aplica zoom mais forte."
        )

        texto_final = st.text_input(
            "Texto de impacto no encerramento",
            value="CONFIRA AGORA",
            max_chars=35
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

        st.divider()

        if st.button("🎬 GERAR VÍDEO MP4", type="primary"):

            if not imagens:
                st.warning("Envie imagens do produto.")

            elif not st.session_state["audio_narracao"]:
                st.warning("Gere a narração primeiro.")

            else:

                try:

                    with st.spinner(
                        "Criando seu vídeo com movimento..."
                    ):

                        video = criar_video(
                            imagens=imagens[:5],
                            audio_bytes=st.session_state["audio_narracao"],
                            texto=st.session_state["texto_narracao"],
                            musica_bytes=musica.getvalue() if musica else None,
                            volume_musica=volume,
                            estilo_video=estilo_video,
                            estilo_legenda=estilo_legenda,
                            tamanho_legenda=tamanho_legenda,
                            posicao_legenda=posicao_legenda,
                            intensidade=intensidade,
                            texto_final=texto_final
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

            Inclua gancho, desenvolvimento,
            sugestões de cenas, narração e chamada para ação.

            Não invente características ou resultados.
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
