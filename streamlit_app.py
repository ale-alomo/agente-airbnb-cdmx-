"""
Asistente Inteligente de Precios Airbnb CDMX
Diplomado en Ciencia de Datos — UNAM, Módulo 5
Alumna: Alejandra Alonso Morales
"""

import streamlit as st
import requests
import json
import re

# ── CONFIGURACIÓN ──────────────────────────────────────────
API_URL = "https://agente-airbnb-cdmx-tnv22wlwcq-uc.a.run.app"

ZONAS_COORDS = {
    'polanco':    (19.432, -99.194), 'condesa':   (19.411, -99.172),
    'roma':       (19.415, -99.160), 'coyoacán':  (19.350, -99.160),
    'coyoacan':   (19.350, -99.160), 'santa fe':  (19.359, -99.268),
    'centro':     (19.432, -99.133), 'reforma':   (19.427, -99.167),
    'xochimilco': (19.256, -99.103), 'narvarte':  (19.390, -99.155),
    'del valle':  (19.385, -99.160), 'pedregal':  (19.340, -99.200),
    'benito juárez': (19.390, -99.160), 'cuauhtémoc': (19.420, -99.150),
    'miguel hidalgo': (19.420, -99.200),
}

EJEMPLOS = [
    "Tengo un departamento completo en Polanco con 2 habitaciones para 4 personas. ¿A cuánto lo rento?",
    "¿Cuánta competencia hay en la Condesa?",
    "¿Cuáles son las zonas con más propiedades en CDMX?",
    "Analiza esta descripción: 'Bonito depa cerca del metro, limpio y cómodo con wifi'",
]

# ── ESTILOS AIRBNB ─────────────────────────────────────────
st.set_page_config(page_title="Asistente Airbnb CDMX", page_icon="🏠", layout="centered")

st.markdown("""
<style>
  /* Paleta Airbnb */
  :root { --airbnb-red: #FF385C; --airbnb-dark: #222222; --airbnb-gray: #717171; --airbnb-light: #F7F7F7; }

  /* Fondo general */
  .stApp { background-color: #ffffff; }

  /* Header */
  .airbnb-header {
    background: linear-gradient(135deg, #FF385C 0%, #FF5A5F 100%);
    border-radius: 16px;
    padding: 24px 32px;
    margin-bottom: 24px;
    color: white;
    text-align: center;
  }
  .airbnb-header h1 { font-size: 2rem; font-weight: 700; margin: 0; letter-spacing: -0.5px; }
  .airbnb-header p  { font-size: 0.95rem; opacity: 0.9; margin: 6px 0 0 0; }

  /* Burbuja usuario */
  .bubble-user {
    background: #FF385C;
    color: white;
    border-radius: 18px 18px 4px 18px;
    padding: 12px 16px;
    margin: 8px 0 8px 15%;
    font-size: 0.95rem;
    line-height: 1.5;
  }

  /* Burbuja agente */
  .bubble-agent {
    background: #F7F7F7;
    color: #222222;
    border-radius: 18px 18px 18px 4px;
    padding: 14px 18px;
    margin: 8px 15% 8px 0;
    font-size: 0.95rem;
    line-height: 1.6;
    border: 1px solid #EBEBEB;
  }

  /* Avatar agente */
  .agent-row { display: flex; align-items: flex-start; gap: 10px; margin-bottom: 4px; }
  .agent-avatar {
    background: #FF385C;
    color: white;
    border-radius: 50%;
    width: 32px; height: 32px;
    display: flex; align-items: center; justify-content: center;
    font-size: 16px; flex-shrink: 0;
  }

  /* Cards de métricas */
  .metric-card {
    background: white;
    border: 1px solid #EBEBEB;
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  }
  .metric-label { color: #717171; font-size: 0.8rem; margin-bottom: 4px; }
  .metric-value { color: #222222; font-size: 1.5rem; font-weight: 700; }

  /* Chips de ejemplos */
  .stButton button {
    background: white !important;
    border: 1.5px solid #DDDDDD !important;
    border-radius: 24px !important;
    color: #222222 !important;
    font-size: 0.82rem !important;
    padding: 6px 14px !important;
    transition: all 0.2s;
  }
  .stButton button:hover {
    border-color: #FF385C !important;
    color: #FF385C !important;
  }

  /* Input */
  .stTextInput input {
    border-radius: 24px !important;
    border: 1.5px solid #DDDDDD !important;
    padding: 12px 20px !important;
    font-size: 0.95rem !important;
  }
  .stTextInput input:focus { border-color: #FF385C !important; box-shadow: 0 0 0 2px rgba(255,56,92,0.15) !important; }

  /* Score bar */
  .score-bar-bg { background: #EBEBEB; border-radius: 8px; height: 10px; margin: 6px 0; }
  .score-bar-fill { background: linear-gradient(90deg, #FF385C, #FF5A5F); border-radius: 8px; height: 10px; }

  /* Ocultar elementos de Streamlit */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 1rem !important; }
</style>
""", unsafe_allow_html=True)


# ── HEADER ────────────────────────────────────────────────
st.markdown("""
<div class="airbnb-header">
  <h1>🏠 Asistente de Precios Airbnb CDMX</h1>
  <p>Powered by Machine Learning · +26,000 propiedades analizadas · Diplomado en Ciencia de Datos UNAM</p>
</div>
""", unsafe_allow_html=True)


# ── ESTADO DEL CHAT ────────────────────────────────────────
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {
            "rol": "agente",
            "texto": (
                "¡Hola! Soy tu asistente inteligente de precios para Airbnb en CDMX 👋\n\n"
                "Puedo ayudarte con:\n"
                "• 💰 **Calcular el precio óptimo** para tu propiedad\n"
                "• 📊 **Analizar la competencia** en tu zona\n"
                "• ✍️ **Evaluar la descripción** de tu anuncio\n\n"
                "Escríbeme en lenguaje natural, como si le preguntaras a un experto en el mercado."
            )
        }
    ]


# ── FUNCIONES DEL AGENTE ───────────────────────────────────
def detectar_intencion(pregunta):
    p = pregunta.lower()
    if any(w in p for w in ['descripci', 'anuncio', 'texto', 'mejoro', 'escribí', 'escribi', 'analiza', 'evalúa', 'evalua']):
        return 'analizar'
    if any(w in p for w in ['cuáles', 'cuales', 'colonias', 'zonas', 'top', 'más propiedades', 'distribu']):
        return 'top_colonias'
    if any(w in p for w in ['competencia', 'superanfitrion', 'cuántos', 'cuantos', 'cuánta', 'cuanta']):
        return 'competencia'
    if any(w in p for w in ['promedio', 'mercado', 'estadística', 'estadistica', 'cuesta en', 'cobran']):
        return 'precio_promedio'
    if any(w in p for w in ['cuánto', 'cuanto', 'precio', 'rento', 'cobrar', 'rentar', 'cuesta', 'poner', 'cobro']):
        return 'predecir'
    return 'predecir'  # default


def extraer_params_precio(pregunta):
    p = pregunta.lower()
    tipo = 'casa/departamento completo' if any(w in p for w in ['departamento', 'depa', 'casa', 'completo', 'apartamento']) else 'cuarto privado'
    hab = 1
    for n, palabras in [(4,['cuatro']),(3,['tres']),(2,['dos','2 hab','2 rec']),(1,['una','un cuarto'])]:
        if str(n) in p or any(w in p for w in palabras):
            if any(w in p for w in ['habitaci','recámara','recamara','cuarto','bedroom']):
                hab = n; break
    cap = int(data['capacidad']) if 'capacidad' in (data := {}) else hab * 2
    for n in range(10, 0, -1):
        if f'{n} persona' in p or f'{n} huésped' in p or f'{n} huesped' in p:
            cap = n; break
    else:
        cap = hab * 2
    lat, lon = 19.411, -99.172
    for zona, coords in ZONAS_COORDS.items():
        if zona in p:
            lat, lon = coords; break
    return dict(tipo_propiedad=tipo, capacidad=cap, habitaciones=hab, camas=hab,
                latitud=lat, longitud=lon, amenidades=20)


def extraer_colonia(pregunta):
    p = pregunta.lower()
    for zona in ZONAS_COORDS:
        if zona in p:
            return zona
    return None


def extraer_texto_descripcion(pregunta):
    match = re.search(r"['\"](.+?)['\"]", pregunta, re.DOTALL)
    if match:
        return match.group(1)
    for trigger in ['analiza:', 'analiza esta', 'evalúa:', 'evalua:', 'descripción:', 'descripcion:']:
        if trigger in pregunta.lower():
            idx = pregunta.lower().index(trigger) + len(trigger)
            return pregunta[idx:].strip()
    return pregunta


def formatear_precio(resultado):
    precio = resultado.get('precio_sugerido_mxn', 0)
    usd    = resultado.get('precio_sugerido_usd', 0)
    seg    = resultado.get('segmento', '')
    desc   = resultado.get('descripcion_segmento', '')
    est    = resultado.get('estrategia_recomendada', '')
    rango  = resultado.get('rango_tipico_del_segmento', '')

    return {
        "tipo": "precio",
        "texto": f"Basándome en el análisis de **+26,000 propiedades** en Airbnb CDMX, el precio óptimo para tu propiedad es:",
        "precio_mxn": precio,
        "precio_usd": usd,
        "segmento": seg,
        "descripcion": desc,
        "estrategia": est,
        "rango": rango,
    }


def formatear_mercado(resultado, tipo):
    if tipo == 'top_colonias':
        colonias = resultado.get('top_colonias', [])
        lineas = ["Aquí están las **zonas con más propiedades** en Airbnb CDMX:\n"]
        for i, c in enumerate(colonias[:5], 1):
            nombre = c.get('neighbourhood_cleansed', '')
            props  = c.get('propiedades', 0)
            prom   = c.get('precio_promedio_mxn', c.get('precio_promedio', ''))
            lineas.append(f"**{i}. {nombre}** — {props:,} propiedades · ${prom:,.0f} MXN/noche promedio")
        return {"tipo": "texto", "texto": "\n".join(lineas)}

    elif tipo == 'competencia':
        comp = resultado.get('competencia', resultado)
        total = comp.get('total_propiedades', 0)
        superh = comp.get('superanfitriones', 'N/D')
        pct   = comp.get('pct_superanfitriones', 'N/D')
        colonia_str = resultado.get('colonia_analizada', '')
        texto = f"En **{colonia_str}** encontré lo siguiente:\n\n"
        texto += f"• 🏠 **{total:,} propiedades** compiten en esta zona\n"
        if superh != 'N/D':
            texto += f"• ⭐ **{superh:,} superanfitriones** ({pct}% del total)\n"
        texto += "\n💡 Con buenas calificaciones puedes convertirte en Superanfitrión y cobrar hasta un 20% más."
        return {"tipo": "texto", "texto": texto}

    else:
        return {"tipo": "texto", "texto": str(resultado)}


def formatear_descripcion(resultado):
    score    = resultado.get('score_calidad', 0)
    nivel    = resultado.get('nivel', '')
    palabras = resultado.get('palabras', 0)
    premium  = resultado.get('keywords_premium', [])
    basicas  = resultado.get('keywords_basicas', [])
    vecindario = resultado.get('keywords_vecindario', [])
    sugerencias = resultado.get('sugerencias', [])
    return {
        "tipo": "descripcion",
        "score": score, "nivel": nivel, "palabras": palabras,
        "premium": premium, "basicas": basicas, "vecindario": vecindario,
        "sugerencias": sugerencias,
    }


def procesar_mensaje(pregunta):
    intencion = detectar_intencion(pregunta)
    try:
        if intencion == 'predecir':
            params = extraer_params_precio(pregunta)
            r = requests.post(f"{API_URL}/predecir", json=params, timeout=30)
            return formatear_precio(r.json())

        elif intencion in ('top_colonias', 'precio_promedio'):
            colonia = extraer_colonia(pregunta)
            payload = {"tipo_consulta": intencion}
            if colonia: payload["colonia"] = colonia
            r = requests.post(f"{API_URL}/mercado", json=payload, timeout=30)
            return formatear_mercado(r.json(), intencion)

        elif intencion == 'competencia':
            colonia = extraer_colonia(pregunta)
            payload = {"tipo_consulta": "competencia"}
            if colonia: payload["colonia"] = colonia
            r = requests.post(f"{API_URL}/mercado", json=payload, timeout=30)
            data = r.json()
            if colonia:
                data['colonia_analizada'] = colonia.title()
            return formatear_mercado(data, 'competencia')

        elif intencion == 'analizar':
            texto = extraer_texto_descripcion(pregunta)
            r = requests.post(f"{API_URL}/analizar", json={"texto_descripcion": texto}, timeout=30)
            return formatear_descripcion(r.json())

    except Exception as e:
        return {"tipo": "texto", "texto": f"⚠️ No pude conectarme a la API en este momento. Error: {e}"}


# ── MOSTRAR CHAT ───────────────────────────────────────────
for msg in st.session_state.mensajes:
    if msg["rol"] == "usuario":
        st.markdown(f'<div class="bubble-user">{msg["texto"]}</div>', unsafe_allow_html=True)
    else:
        contenido = msg.get("contenido", None)
        texto     = msg["texto"]

        st.markdown(f"""
        <div class="agent-row">
          <div class="agent-avatar">🏠</div>
          <div class="bubble-agent">{texto.replace(chr(10), '<br>')}</div>
        </div>
        """, unsafe_allow_html=True)

        if contenido:
            tipo = contenido.get("tipo")

            if tipo == "precio":
                c1, c2 = st.columns(2)
                c1.markdown(f"""<div class="metric-card">
                  <div class="metric-label">💵 Precio sugerido</div>
                  <div class="metric-value">${contenido['precio_mxn']:,.0f} MXN</div>
                  <div style="color:#717171;font-size:0.8rem">≈ ${contenido['precio_usd']:,.0f} USD por noche</div>
                </div>""", unsafe_allow_html=True)
                c2.markdown(f"""<div class="metric-card">
                  <div class="metric-label">📌 Segmento de mercado</div>
                  <div class="metric-value" style="font-size:1rem">{contenido['segmento']}</div>
                  <div style="color:#717171;font-size:0.8rem">{contenido['rango']}</div>
                </div>""", unsafe_allow_html=True)
                st.info(f"**Estrategia:** {contenido['estrategia']}")

            elif tipo == "descripcion":
                score = contenido['score']
                color = "#00A699" if score >= 70 else "#FF5A5F" if score < 45 else "#FFB400"
                pct   = score
                st.markdown(f"""
                <div style="margin:8px 0 4px 0">
                  <span style="color:{color};font-weight:700;font-size:1.1rem">Score: {score}/100</span>
                  <span style="color:#717171;font-size:0.85rem;margin-left:8px">{contenido['nivel']}</span>
                </div>
                <div class="score-bar-bg"><div class="score-bar-fill" style="width:{pct}%;background:{color}"></div></div>
                <div style="color:#717171;font-size:0.8rem;margin-bottom:8px">{contenido['palabras']} palabras</div>
                """, unsafe_allow_html=True)

                col1, col2, col3 = st.columns(3)
                def chip(label, items, ok_color):
                    if items:
                        return f'<span style="color:{ok_color}">✅ {label}:</span> {", ".join(items)}'
                    return f'<span style="color:#FF5A5F">❌ Sin {label.lower()}</span>'
                col1.markdown(chip("Premium", contenido['premium'], "#00A699"), unsafe_allow_html=True)
                col2.markdown(chip("Amenidades", contenido['basicas'], "#00A699"), unsafe_allow_html=True)
                col3.markdown(chip("Zona", contenido['vecindario'], "#00A699"), unsafe_allow_html=True)

                if contenido['sugerencias']:
                    with st.expander("💡 Ver sugerencias de mejora"):
                        for s in contenido['sugerencias']:
                            st.markdown(f"- {s}")


# ── INPUT ──────────────────────────────────────────────────
st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

# Chips de ejemplos (solo si el chat está vacío o en el primer mensaje)
if len(st.session_state.mensajes) <= 1:
    st.markdown("<p style='color:#717171;font-size:0.85rem;margin-bottom:8px'>Prueba con alguno de estos ejemplos:</p>", unsafe_allow_html=True)
    cols = st.columns(2)
    for i, ejemplo in enumerate(EJEMPLOS):
        if cols[i % 2].button(ejemplo[:55] + "…", key=f"ej_{i}"):
            st.session_state._pregunta_rapida = ejemplo
            st.rerun()

# Input de texto
with st.form("chat_form", clear_on_submit=True):
    col_input, col_btn = st.columns([5, 1])
    pregunta = col_input.text_input(
        "mensaje",
        placeholder="Escríbeme una pregunta sobre tu propiedad...",
        label_visibility="collapsed"
    )
    enviado = col_btn.form_submit_button("➤", use_container_width=True)

# Procesar pregunta rápida (chips)
if "_pregunta_rapida" in st.session_state:
    pregunta = st.session_state.pop("_pregunta_rapida")
    enviado = True

if enviado and pregunta.strip():
    st.session_state.mensajes.append({"rol": "usuario", "texto": pregunta})

    with st.spinner(""):
        resultado = procesar_mensaje(pregunta)

    tipo = resultado.get("tipo")
    texto_respuesta = resultado.get("texto", "")

    if tipo == "precio":
        intro = texto_respuesta
    elif tipo == "descripcion":
        intro = f"He analizado tu descripción con nuestro modelo de NLP:"
    else:
        intro = texto_respuesta

    st.session_state.mensajes.append({
        "rol": "agente",
        "texto": intro,
        "contenido": resultado if tipo in ("precio", "descripcion") else None
    })
    st.rerun()

# ── FOOTER ────────────────────────────────────────────────
st.markdown("""
<div style='text-align:center;color:#B0B0B0;font-size:0.75rem;margin-top:24px'>
  🤖 Random Forest (M2) + K-Means (M3) + Google Cloud Functions · Diplomado en Ciencia de Datos UNAM
</div>
""", unsafe_allow_html=True)
