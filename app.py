import base64
import html
import json
import re
from datetime import datetime

import joblib
import streamlit as st

from preprocesamiento import limpiar_texto

AZUL_UPQ = "#1B3A8C"
ROJO_UPQ = "#C8102E"

MENSAJE_FALLBACK = (
    "Lo siento, no entendí tu pregunta o no tengo información sobre ese tema. "
    "Revisa en el menú de la izquierda los temas que conozco e intenta escribirlo de otra forma."
)

TEMAS = [
    "Carreras", "Posgrado", "Modelo educativo", "Reinscripción", "Carga académica",
    "Transporte", "Credencial", "Contraseñas", "Bajas", "Cambio de carrera",
        "Servicio social", "Ubicación y contacto", "Deportes y cultura", "Admisión",
    "Cafeterías y OXXO", "Instalaciones",
]

PREGUNTAS_RAPIDAS = [
    "¿Qué carreras tienen?",
    "¿Cuánto cuesta la reinscripción?",
    "¿A qué hora pasa el camión?",
    "Perdí mi credencial",
    "¿Cuándo es el examen de admisión?",
]


@st.cache_resource
def cargar_modelo():
    modelo = joblib.load("modelo.pkl")
    vectorizador = joblib.load("vectorizador.pkl")
    with open("respuestas.json", encoding="utf-8") as f:
        datos = json.load(f)
    return modelo, vectorizador, datos

@st.cache_resource
def imagen_base64(ruta: str) -> str:
    tipo = "image/svg+xml" if ruta.endswith(".svg") else "image/png"
    with open(ruta, "rb") as f:
        return f"data:{tipo};base64," + base64.b64encode(f.read()).decode()


modelo, vectorizador, datos = cargar_modelo()
respuestas = datos["respuestas"]
UMBRAL = datos["umbral"]
F1_MODELO = datos.get("f1", 0.88)
FECHA_MODELO = datos.get("fecha_entrenamiento", "Sin fecha")
FOTOS_BOT = [("Polo", imagen_base64("assets/polo.png")), ("Poli", imagen_base64("assets/poli.png"))]
FOTO_USUARIO = imagen_base64("assets/cardenal.svg")


def responder(pregunta: str):
    texto = limpiar_texto(pregunta)
    vector = vectorizador.transform([texto])
    probabilidades = modelo.predict_proba(vector)[0]
    indice = probabilidades.argmax()
    intencion = modelo.classes_[indice]
    confianza = float(probabilidades[indice])

    if confianza < UMBRAL:
        return MENSAJE_FALLBACK, "fallback", confianza
    return respuestas[intencion], intencion, confianza


st.set_page_config(page_title="Asistente UPQ", layout="centered")

st.markdown(f"""
<style>
    .stApp, [data-testid="stBottom"] > div {{ background: #FFFFFF; }}
    #MainMenu, footer, [data-testid="stMainMenu"], [data-testid="stAppDeployButton"],
    [data-testid="stToolbarActions"], [data-testid="stDecoration"] {{ display: none; }}
    [data-testid="stHeader"] {{ background: transparent; pointer-events: none; }}
    [data-testid="stHeader"] * {{ pointer-events: auto; }}
    [data-testid="stExpandSidebarButton"] {{ background: {AZUL_UPQ}; border-radius: 50%; }}
    [data-testid="stExpandSidebarButton"] span {{ color: #FFFFFF !important; }}
    .block-container {{ padding-top: 0; padding-bottom: 6rem; }}

    div[data-testid="stElementContainer"]:has(.encabezado) {{
        position: sticky; top: 0; z-index: 999; background: #FFFFFF;
    }}
    .encabezado {{ text-align: center; padding: 1.4rem 0 .8rem 0; border-bottom: 4px solid {ROJO_UPQ}; background: #FFFFFF; }}
    .titulo {{ font-size: 1.8rem; font-weight: 800; color: {AZUL_UPQ} !important; letter-spacing: .5px; line-height: 1.4; }}
    .titulo span {{ color: {ROJO_UPQ} !important; }}
    .subtitulo {{ color: #666; font-size: .95rem; }}

    .fila {{ display: flex; align-items: flex-end; gap: .5rem; margin: .7rem 0; }}
    .fila.usuario {{ flex-direction: row-reverse; }}
    .avatar {{ width: 38px; height: 38px; border-radius: 50%; object-fit: cover; flex-shrink: 0;
              box-shadow: 0 1px 4px rgba(0,0,0,.2); }}
    .bot .avatar {{ border: 2px solid {ROJO_UPQ}; }}
    .usuario .avatar {{ border: 2px solid {AZUL_UPQ}; }}
    .burbuja {{ max-width: 75%; padding: .7rem 1rem; border-radius: 16px; color: #FFFFFF;
               font-size: .97rem; line-height: 1.45; box-shadow: 0 2px 6px rgba(0,0,0,.08); }}
    .usuario .burbuja {{ background: {AZUL_UPQ}; border-bottom-right-radius: 4px; }}
    .bot .burbuja {{ background: {ROJO_UPQ}; border-bottom-left-radius: 4px; }}
    .nombre {{ font-size: .75rem; font-weight: 700; opacity: .85; margin-bottom: .15rem; }}
    .hora {{ font-size: .68rem; opacity: .75; text-align: right; margin-top: .2rem; }}
    .burbuja a {{ color: #FFFFFF; text-decoration: underline; font-weight: 600; }}
    .detalle {{ font-size: .75rem; color: #777; margin: -.3rem 0 .3rem 3.2rem; }}

    [data-testid="stChatInput"] {{ border: 2px solid {AZUL_UPQ}; border-radius: 12px; background: #FFFFFF; }}

    [data-testid="stSidebar"] {{ background: #F3F5FA; border-right: 3px solid {AZUL_UPQ}; }}
    .presentacion {{ display: flex; align-items: center; gap: .7rem; background: #FFFFFF; border-radius: 14px;
                    padding: .8rem; box-shadow: 0 2px 8px rgba(27,58,140,.08); border-left: 5px solid {ROJO_UPQ}; }}
    .presentacion img {{ width: 50px; height: 50px; border-radius: 50%; border: 2px solid {ROJO_UPQ}; object-fit: cover; }}
    .presentacion b {{ color: {AZUL_UPQ}; font-size: .95rem; }}
    .presentacion p {{ margin: 0; font-size: .8rem; color: #555; line-height: 1.3; }}
    .seccion {{ font-size: .78rem; font-weight: 700; color: #8A93A8; text-transform: uppercase;
               letter-spacing: .8px; margin: 1.1rem 0 .4rem .2rem; }}
    [data-testid="stSidebar"] .stButton button {{
        background: #FFFFFF; border: 1px solid #D5DBEA; border-radius: 10px;
        color: {AZUL_UPQ}; font-size: .85rem; justify-content: flex-start;
    }}
    [data-testid="stSidebar"] .stButton button:hover {{ border-color: {ROJO_UPQ}; color: {ROJO_UPQ}; }}
    [data-testid="stSidebar"] [data-testid="stExpander"] details {{
        background: #FFFFFF; border: none; border-radius: 12px; box-shadow: 0 2px 8px rgba(27,58,140,.08);
    }}
    [data-testid="stSidebar"] [data-testid="stExpander"] summary {{ color: {AZUL_UPQ}; font-weight: 600; }}
    .chip {{ display: inline-block; background: #EEF1F8; color: {AZUL_UPQ}; border-radius: 999px;
            padding: .15rem .6rem; margin: .15rem .1rem; font-size: .75rem; font-weight: 600; }}
    .dato {{ display: flex; justify-content: space-between; font-size: .85rem; padding: .25rem 0;
            border-bottom: 1px dashed #E2E6F0; color: #333; }}
    .dato b {{ color: {ROJO_UPQ}; }}
    .contacto {{ font-size: .85rem; color: #333; line-height: 1.7; }}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="encabezado">
    <div class="titulo">UNIVERSIDAD <span>POLITÉCNICA</span> DE QUERÉTARO</div>
    <div class="subtitulo">Asistente de información oficial</div>
</div>
""", unsafe_allow_html=True)


def enlazar(texto: str) -> str:
    texto = html.escape(texto)
    texto = re.sub(r"(www\.[\w.-]*\w)", r'<a href="https://\1" target="_blank">\1</a>', texto)
    texto = re.sub(r"([\w.-]+@[\w.-]*\w)", r'<a href="mailto:\1">\1</a>', texto)
    return texto

def burbuja(rol: str, texto: str, detalle: str = "", turno_bot: int = 0, hora: str = ""):
    if rol == "usuario":
        nombre, foto = "Tú", FOTO_USUARIO
    else:
        nombre, foto = FOTOS_BOT[turno_bot % 2]
    st.markdown(
        f'<div class="fila {rol}"><img class="avatar" src="{foto}">'
        f'<div class="burbuja"><div class="nombre">{nombre}</div>{enlazar(texto)}'
        f'<div class="hora">{hora}</div></div></div>',
        unsafe_allow_html=True,
    )
    if detalle:
        st.markdown(f'<div class="detalle">{detalle}</div>', unsafe_allow_html=True)


def usar_pregunta_rapida(texto: str):
    st.session_state.pregunta_pendiente = texto


with st.sidebar:
    st.markdown(f"""
    <div class="presentacion">
        <img src="{FOTOS_BOT[0][1]}">
        <div><b>¡Hola, somos Polo y Poli!</b>
        <p>Resolvemos tus dudas con información oficial de la UPQ.</p></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="seccion">Preguntas rápidas</div>', unsafe_allow_html=True)
    for i, p in enumerate(PREGUNTAS_RAPIDAS):
        st.button(p, key=f"rapida_{i}", on_click=usar_pregunta_rapida, args=(p,), width="stretch")

    st.markdown('<div class="seccion">Información</div>', unsafe_allow_html=True)
    with st.expander("Temas que conozco"):
        st.markdown("".join(f'<span class="chip">{t}</span>' for t in TEMAS), unsafe_allow_html=True)
    with st.expander("Sobre el modelo"):
        st.markdown(f"""
            <div class="dato"><span>Algoritmo</span><b>SVM lineal</b></div>
            <div class="dato"><span>Vectorización</span><b>TF-IDF</b></div>
            <div class="dato"><span>Intenciones</span><b>{len(respuestas)}</b></div>
            <div class="dato"><span>F1-score (prueba)</span><b>{F1_MODELO:.2f}</b></div>
            <div class="dato"><span>Umbral de confianza</span><b>{UMBRAL:.2f}</b></div>
            <div class="dato"><span>Entrenado el</span><b>{FECHA_MODELO}</b></div>
        """, unsafe_allow_html=True)
    with st.expander("Contacto UPQ"):
        st.markdown('<div class="contacto">Tel. 442 101 9000<br>comunicacion@upq.mx<br>www.upq.mx</div>',
                    unsafe_allow_html=True)

    st.markdown('<div class="seccion">Opciones</div>', unsafe_allow_html=True)
    mostrar_detalles = st.toggle("Mostrar intención y confianza", value=True)
    if st.button("Borrar conversación", key="borrar", width="stretch"):
        st.session_state.mensajes = []
        st.rerun()

if not st.session_state.get("mensajes"):
    st.session_state.mensajes = [{
        "rol": "bot",
        "texto": "¡Hola! Somos Polo y Poli, los asistentes virtuales de la UPQ. Pregúntanos sobre carreras, "
                 "reinscripción, transporte, credencial, servicio social y otros trámites.",
        "hora": datetime.now().strftime("%H:%M"),
    }]

pregunta = st.chat_input("Escribe tu pregunta...") or st.session_state.pop("pregunta_pendiente", None)
if pregunta:
    hora = datetime.now().strftime("%H:%M")
    st.session_state.mensajes.append({"rol": "usuario", "texto": pregunta, "hora": hora})
    respuesta, intencion, confianza = responder(pregunta)
    st.session_state.mensajes.append({
        "rol": "bot", "texto": respuesta, "hora": hora, "intencion": intencion,
        "detalle": f"Intención: {intencion} · Confianza: {confianza:.0%}",
    })

turno_bot = 0
for msg in st.session_state.mensajes:
    burbuja(msg["rol"], msg["texto"], msg.get("detalle", "") if mostrar_detalles else "", turno_bot, msg.get("hora", ""))
    if msg["rol"] == "bot":
        turno_bot += 1

total_preguntas = sum(1 for m in st.session_state.mensajes if m["rol"] == "usuario")
no_entendidas = sum(1 for m in st.session_state.mensajes if m.get("intencion") == "fallback")
conversacion = "\n\n".join(
    f'{"Tú" if m["rol"] == "usuario" else "Asistente UPQ"} ({m.get("hora", "")}): {m["texto"]}'
    for m in st.session_state.mensajes
)

with st.sidebar:
    st.markdown('<div class="seccion">Esta conversación</div>', unsafe_allow_html=True)
    st.markdown(f"""
        <div class="dato"><span>Preguntas hechas</span><b>{total_preguntas}</b></div>
        <div class="dato"><span>No entendidas</span><b>{no_entendidas}</b></div>
    """, unsafe_allow_html=True)
    st.download_button("Descargar conversación", conversacion, file_name="conversacion_upq.txt",
                       mime="text/plain", width="stretch")