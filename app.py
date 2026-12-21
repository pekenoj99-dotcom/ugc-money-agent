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
