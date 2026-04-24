import streamlit as st
import streamlit.components.v1 as components
from groq import Groq
import json, re, base64

# ── Session state ──────────────────────────────────────────────────────────────
for k, v in [("recipe", None), ("servings_used", 2), ("history", []), ("ingredients_input", "")]:
    if k not in st.session_state:
        st.session_state[k] = v

st.set_page_config(page_title="Chef IA", page_icon="🍳", layout="centered")

# API key desde secretos de Streamlit Cloud (los usuarios no la ven)
api_key = st.secrets["GROQ_API_KEY"]

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

[data-testid="stApp"],
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
[data-testid="block-container"],
.main, section.main, .block-container, .stApp {
    background: transparent !important;
    background-color: transparent !important;
}
.block-container { padding-top: 0 !important; max-width: 820px; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(6,6,18,0.9) !important;
    backdrop-filter: blur(24px);
    border-right: 1px solid rgba(255,255,255,0.07);
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] .stMarkdown { color: #b8c8e8 !important; }
[data-testid="stSidebar"] a { color: #7eb8ff !important; }
[data-testid="stSidebar"] button {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    color: #c8d8f0 !important;
    border-radius: 0.5rem !important;
    font-size: 0.82rem !important;
    text-align: left !important;
}
[data-testid="stSidebar"] button:hover {
    background: rgba(255,255,255,0.12) !important;
}

/* Hero */
.hero {
    text-align: center;
    padding: 6rem 2rem 3rem;
    color: white;
}
.hero-emoji { font-size: 4.5rem; line-height: 1; }
.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 3.5rem;
    color: #fff;
    margin: 0.5rem 0 0.25rem;
    text-shadow: 0 2px 30px rgba(0,0,0,0.6);
    letter-spacing: -1px;
}
.hero p { color: rgba(255,255,255,0.72); font-size: 1.05rem; line-height: 1.6; margin: 0.5rem 0 0; }
.hero-badge {
    display: inline-block;
    background: rgba(255,165,0,0.18);
    border: 1px solid rgba(255,165,0,0.4);
    color: #ffb74d;
    border-radius: 2rem;
    padding: 0.28rem 1.1rem;
    font-size: 0.76rem;
    margin-top: 1.1rem;
    font-weight: 700;
    letter-spacing: 0.12em;
}

/* Labels del formulario */
[data-testid="stTextArea"] label,
[data-testid="stNumberInput"] label,
[data-testid="stSelectbox"] label,
[data-testid="stSlider"] label,
[data-testid="stFileUploader"] label { color: rgba(255,255,255,0.88) !important; font-weight: 600 !important; }

/* Expander */
[data-testid="stExpander"] { background: rgba(255,255,255,0.06) !important; border: 1px solid rgba(255,255,255,0.1) !important; border-radius: 0.75rem !important; }
[data-testid="stExpander"] summary { color: rgba(255,255,255,0.85) !important; }

/* Botón principal */
div[data-testid="stButton"] > button[kind="primary"] {
    background: linear-gradient(135deg, #e65100, #ff6d00) !important;
    border: none !important; border-radius: 0.75rem !important;
    font-size: 1.05rem !important; font-weight: 700 !important;
    padding: 0.75rem !important; color: white !important;
    box-shadow: 0 4px 20px rgba(230,81,0,0.45) !important;
}
div[data-testid="stButton"] > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(230,81,0,0.6) !important;
}

/* Tarjetas resultado */
.card {
    background: rgba(255,255,255,0.96);
    border-radius: 1rem; padding: 1.5rem;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3); height: 100%;
}
.card h3 { margin-top:0; font-size:0.8rem; font-weight:700; color:#1a1a2e; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:1rem; }
.ing-item { display:flex; align-items:center; padding:0.42rem 0; border-bottom:1px solid #f0f0f0; font-size:0.88rem; color:#333; }
.ing-item:last-child { border-bottom:none; }
.ing-qty { background:#fff3e0; color:#e65100; border-radius:0.4rem; padding:0.12rem 0.45rem; font-weight:700; font-size:0.8rem; margin-right:0.55rem; white-space:nowrap; }
.step-item { display:flex; gap:0.7rem; padding:0.55rem 0; border-bottom:1px solid #f0f0f0; font-size:0.86rem; color:#444; line-height:1.5; }
.step-item:last-child { border-bottom:none; }
.step-num { background:linear-gradient(135deg,#1a1a2e,#0f3460); color:white; border-radius:50%; width:25px; height:25px; min-width:25px; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:0.76rem; margin-top:2px; }

/* Métricas */
.meta-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:0.7rem; margin:1.5rem 0; }
.meta-box { background:rgba(255,255,255,0.1); backdrop-filter:blur(12px); border:1px solid rgba(255,255,255,0.16); border-radius:0.75rem; padding:0.9rem 0.5rem; text-align:center; }
.meta-val { font-size:1.15rem; font-weight:800; color:#fff; }
.meta-lbl { font-size:0.64rem; color:rgba(255,255,255,0.58); margin-top:0.18rem; text-transform:uppercase; letter-spacing:0.06em; }

/* Nombre plato */
.dish-title { font-family:'Playfair Display',serif; font-size:2.1rem; color:#fff; margin:2rem 0 0.2rem; text-shadow:0 2px 16px rgba(0,0,0,0.6); }
.dish-desc { color:rgba(255,255,255,0.68); font-size:0.98rem; font-style:italic; margin-bottom:0; }

/* Nutrición */
.nutri-grid { display:grid; grid-template-columns:repeat(5,1fr); gap:0.55rem; margin-top:0.7rem; }
.nutri-box { border-radius:0.75rem; padding:0.8rem 0.3rem; text-align:center; }
.nutri-val { font-size:1.05rem; font-weight:800; color:#1a1a2e; }
.nutri-lbl { font-size:0.61rem; color:#666; margin-top:0.12rem; text-transform:uppercase; letter-spacing:0.04em; }
.nc-cal { background:#fff3e0; } .nc-pro { background:#e8f5e9; }
.nc-fat { background:#fce4ec; } .nc-car { background:#e3f2fd; } .nc-fib { background:#f3e5f5; }

/* Tip y maridaje */
.tip-box { background:rgba(255,248,225,0.94); border-left:4px solid #ffa000; border-radius:0 0.75rem 0.75rem 0; padding:0.9rem 1.1rem; margin-top:1rem; font-size:0.88rem; color:#4a3500; }
.pair-box { background:rgba(232,245,233,0.94); border-left:4px solid #43a047; border-radius:0 0.75rem 0.75rem 0; padding:0.9rem 1.1rem; margin-top:1rem; font-size:0.88rem; color:#1b3a1b; }

/* Scroll hint */
.scroll-hint { text-align:center; color:rgba(255,255,255,0.42); font-size:0.78rem; padding:1.2rem 0 0.3rem; letter-spacing:0.08em; animation:pulse 2.2s infinite; }
@keyframes pulse { 0%,100%{opacity:.42} 50%{opacity:.85} }

/* Tabs */
[data-testid="stTabs"] [data-testid="stTab"] { color:rgba(255,255,255,0.65) !important; }
[data-testid="stTabPanel"] { background:rgba(255,255,255,0.04) !important; border-radius:0.75rem; }

/* Sección label */
.sec-lbl { color:rgba(255,255,255,0.48); font-size:0.73rem; font-weight:700; text-transform:uppercase; letter-spacing:0.1em; margin:1.8rem 0 0.65rem; }

/* Botones de acción secundaria */
.action-row { display:flex; gap:0.75rem; margin-top:1.5rem; flex-wrap:wrap; }
.action-btn {
    background:rgba(255,255,255,0.1); backdrop-filter:blur(10px);
    border:1px solid rgba(255,255,255,0.2); color:rgba(255,255,255,0.85);
    padding:0.55rem 1.2rem; border-radius:2rem; cursor:pointer;
    font-size:0.88rem; font-family:inherit; transition:all .2s;
}
.action-btn:hover { background:rgba(255,255,255,0.18); }

/* Valoración */
.rating-row { display:flex; align-items:center; gap:0.5rem; margin-top:1.2rem; flex-wrap:wrap; }
.rating-label { color:rgba(255,255,255,0.6); font-size:0.85rem; margin-right:0.25rem; }

/* Print */
@media print {
    [data-testid="stSidebar"], .hero, .scroll-hint,
    div[data-testid="stButton"], [data-testid="stExpander"],
    #chef-bg-video, .action-row, .rating-row,
    iframe, [data-testid="stTabs"] > div:first-child { display:none !important; }
    [data-testid="stApp"],[data-testid="stMain"],
    .block-container,.card,.meta-box,.nutri-box,
    .tip-box,.pair-box { background:white !important; color:black !important; box-shadow:none !important; }
    .dish-title,.dish-desc,.meta-val,.sec-lbl { color:#111 !important; text-shadow:none !important; }
    .meta-lbl { color:#555 !important; }
    * { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
}

#MainMenu, footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

# ── Vídeo de fondo ─────────────────────────────────────────────────────────────
st.markdown("""
<video id="chef-bg-video" src="./app/static/chef.mp4" muted playsinline preload="auto"
       style="position:fixed;top:0;left:0;width:100vw;height:100vh;
              object-fit:cover;z-index:-2;pointer-events:none;"></video>
<div style="position:fixed;top:0;left:0;width:100vw;height:100vh;
            background:linear-gradient(160deg,rgba(4,4,16,.72) 0%,rgba(4,4,16,.52) 100%);
            z-index:-1;pointer-events:none;"></div>
""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🍳 Chef IA")
    st.caption("Tu asistente culinario inteligente")
    st.divider()

    if st.session_state.history:
        st.divider()
        st.markdown("### 📚 Recetas guardadas")
        for i, item in enumerate(reversed(st.session_state.history[-6:])):
            if st.button(f"🍽️ {item['name']}", key=f"h{i}", use_container_width=True):
                st.session_state.recipe = item["recipe"]
                st.session_state.servings_used = item["servings"]
                st.rerun()

# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-emoji">🍳</div>
    <h1>Chef IA</h1>
    <p>Dime qué ingredientes tienes y crearé una receta completa<br>
       con cantidades exactas e información nutricional.</p>
    <span class="hero-badge">✨ GRATIS · SIN REGISTRO</span>
</div>
""", unsafe_allow_html=True)

# ── Foto de nevera (opcional) ──────────────────────────────────────────────────
with st.expander("📸 Detectar ingredientes desde foto (opcional)"):
    uploaded = st.file_uploader("Sube una foto de tu nevera o ingredientes",
                                type=["jpg", "jpeg", "png"], label_visibility="collapsed")
    if uploaded:
        st.image(uploaded, width=280)
        if st.button("🔍 Analizar foto y detectar ingredientes", use_container_width=True):
            with st.spinner("Analizando imagen..."):
                try:
                    img_bytes = uploaded.getvalue()
                    img_b64 = base64.b64encode(img_bytes).decode()
                    mime = "image/jpeg" if uploaded.name.lower().endswith(("jpg","jpeg")) else "image/png"
                    client = Groq(api_key=api_key)
                    resp = client.chat.completions.create(
                        model="llama-3.2-11b-vision-preview",
                        messages=[{"role": "user", "content": [
                            {"type": "text", "text": "Identifica todos los ingredientes alimentarios que ves en esta imagen. Responde SOLO con los ingredientes separados por comas, sin texto adicional ni explicaciones."},
                            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{img_b64}"}}
                        ]}],
                        max_tokens=200
                    )
                    detected = resp.choices[0].message.content.strip()
                    st.session_state.ingredients_input = detected
                    st.success(f"✅ Detectados: {detected}")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error al analizar: {e}")

# ── Formulario ─────────────────────────────────────────────────────────────────
ingredients = st.text_area(
    "🥕 ¿Qué ingredientes tienes?",
    placeholder="Ejemplo: pollo, arroz, cebolla, tomate, ajo, aceite de oliva...",
    height=110, help="Separa los ingredientes con comas",
    key="ingredients_input"
)

c1, c2, c3, c4 = st.columns([1, 2, 2, 2])
servings = c1.number_input("👥 Pers.", min_value=1, max_value=12, value=2)
dietary  = c2.selectbox("🥗 Dieta", ["Sin restricciones","Vegetariano","Vegano","Sin gluten","Sin lactosa"])
max_time = c3.slider("⏱️ Tiempo máx. (min)", 15, 120, 60, step=5)
macro    = c4.selectbox("🎯 Foco nutricional", ["Equilibrada","Alta en proteína","Baja en carbos","Baja en grasas"])

generate = st.button("🧑‍🍳 Crear mi receta", use_container_width=True, type="primary")

# ── Generar receta ─────────────────────────────────────────────────────────────
if generate:
    if not ingredients.strip():
        st.warning("⚠️ Escribe los ingredientes que tienes disponibles.")
    else:
        with st.spinner("🔮 Creando tu receta personalizada..."):
            try:
                client = Groq(api_key=api_key)
                extras = []
                if dietary != "Sin restricciones":
                    extras.append(f"La receta debe ser {dietary.lower()}.")
                extras.append(f"El tiempo total (preparación + cocción) no debe superar {max_time} minutos.")
                if macro != "Equilibrada":
                    extras.append(f"Optimiza la receta para un perfil nutricional {macro.lower()}.")
                nota = " ".join(extras)

                prompt = f"""Eres un chef profesional y nutricionista certificado.

Ingredientes disponibles: {ingredients}
Número de personas: {servings}
{nota}

Crea una receta completa y deliciosa. Responde ÚNICAMENTE con un objeto JSON válido,
sin texto adicional antes ni después, con exactamente esta estructura:

{{
  "nombre_plato": "nombre creativo del plato",
  "descripcion": "descripción apetitosa de 2-3 líneas",
  "tiempo_preparacion": "15",
  "tiempo_coccion": "30",
  "dificultad": "Fácil",
  "ingredientes": [
    {{"nombre": "nombre", "cantidad": "200", "unidad": "g"}}
  ],
  "pasos": [
    "Paso 1 completo y detallado.",
    "Paso 2 completo y detallado."
  ],
  "nutricional_por_persona": {{
    "calorias": 450, "proteinas_g": 35.0, "grasas_g": 12.0,
    "carbohidratos_g": 50.0, "fibra_g": 4.0
  }},
  "nutricional_total": {{
    "calorias": 900, "proteinas_g": 70.0, "grasas_g": 24.0,
    "carbohidratos_g": 100.0, "fibra_g": 8.0
  }},
  "consejo_chef": "consejo profesional breve",
  "maridaje": "sugerencia de bebida o acompañamiento"
}}

nutricional_total = exactamente {servings}x nutricional_por_persona.
Usa bases de datos nutricionales estándar."""

                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": prompt}]
                )
                raw = response.choices[0].message.content.strip()
                match = re.search(r"\{.*\}", raw, re.DOTALL)
                recipe_data = json.loads(match.group() if match else raw)

                st.session_state.recipe = recipe_data
                st.session_state.servings_used = servings

                # Guardar en historial (máx. 10)
                st.session_state.history.append({
                    "name": recipe_data["nombre_plato"],
                    "recipe": recipe_data,
                    "servings": servings
                })
                st.session_state.history = st.session_state.history[-10:]

            except json.JSONDecodeError:
                st.error("❌ Error al procesar la respuesta. Intenta de nuevo.")
            except Exception as e:
                st.error(f"❌ Error: {e}")

# ── Mostrar receta ─────────────────────────────────────────────────────────────
if st.session_state.recipe:
    recipe  = st.session_state.recipe
    servings = st.session_state.servings_used

    st.markdown('<p class="scroll-hint">↓ Desliza para ver la receta · el vídeo sigue tu scroll ↓</p>', unsafe_allow_html=True)

    st.markdown(f'<p class="dish-title">🍽️ {recipe["nombre_plato"]}</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="dish-desc">{recipe["descripcion"]}</p>', unsafe_allow_html=True)

    st.markdown(f"""
    <div class="meta-grid">
      <div class="meta-box"><div class="meta-val">⏱️ {recipe['tiempo_preparacion']}'</div><div class="meta-lbl">Preparación</div></div>
      <div class="meta-box"><div class="meta-val">🔥 {recipe['tiempo_coccion']}'</div><div class="meta-lbl">Cocción</div></div>
      <div class="meta-box"><div class="meta-val">📊 {recipe['dificultad']}</div><div class="meta-lbl">Dificultad</div></div>
      <div class="meta-box"><div class="meta-val">👥 {servings}</div><div class="meta-lbl">Personas</div></div>
    </div>
    """, unsafe_allow_html=True)

    cl, cr = st.columns(2)
    with cl:
        rows = "".join(f'<div class="ing-item"><span class="ing-qty">{i["cantidad"]} {i["unidad"]}</span>{i["nombre"]}</div>'
                       for i in recipe["ingredientes"])
        st.markdown(f'<div class="card"><h3>🛒 Ingredientes</h3>{rows}</div>', unsafe_allow_html=True)
    with cr:
        steps = "".join(f'<div class="step-item"><span class="step-num">{n}</span><span>{p}</span></div>'
                        for n, p in enumerate(recipe["pasos"], 1))
        st.markdown(f'<div class="card"><h3>📋 Preparación</h3>{steps}</div>', unsafe_allow_html=True)

    st.markdown('<p class="sec-lbl">📊 Información Nutricional</p>', unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Por persona", f"Total ({servings} personas)"])

    def nutri_html(n):
        return f"""<div class="nutri-grid">
          <div class="nutri-box nc-cal"><div class="nutri-val">{n['calorias']}</div><div class="nutri-lbl">🔥 kcal</div></div>
          <div class="nutri-box nc-pro"><div class="nutri-val">{n['proteinas_g']}g</div><div class="nutri-lbl">💪 Proteína</div></div>
          <div class="nutri-box nc-fat"><div class="nutri-val">{n['grasas_g']}g</div><div class="nutri-lbl">🥑 Grasas</div></div>
          <div class="nutri-box nc-car"><div class="nutri-val">{n['carbohidratos_g']}g</div><div class="nutri-lbl">🍞 Carbos</div></div>
          <div class="nutri-box nc-fib"><div class="nutri-val">{n['fibra_g']}g</div><div class="nutri-lbl">🌾 Fibra</div></div>
        </div>"""

    with tab1: st.markdown(nutri_html(recipe["nutricional_por_persona"]), unsafe_allow_html=True)
    with tab2: st.markdown(nutri_html(recipe["nutricional_total"]), unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1: st.markdown(f'<div class="tip-box">💡 <strong>Consejo del chef</strong><br>{recipe["consejo_chef"]}</div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="pair-box">🍷 <strong>Maridaje</strong><br>{recipe["maridaje"]}</div>', unsafe_allow_html=True)

    # ── Valoración ──────────────────────────────────────────────────────────────
    st.markdown('<p class="sec-lbl">¿Qué te ha parecido?</p>', unsafe_allow_html=True)
    rcols = st.columns(7)
    emojis = [("😕","No me convence"), ("😐","Regular"), ("🙂","Bien"), ("😊","¡Genial!"), ("🤩","¡Espectacular!")]
    for i, (emoji, label) in enumerate(emojis):
        if rcols[i].button(emoji, key=f"r{i}", help=label):
            st.toast(f"{emoji} ¡Gracias por tu valoración!")

    # ── Regenerar + Imprimir ────────────────────────────────────────────────────
    ba, bb = st.columns(2)
    if ba.button("🔄 Generar otra receta", use_container_width=True):
        st.session_state.recipe = None
        st.rerun()

    # Botón imprimir vía JS
    components.html("""
    <div style="margin-top:0.2rem;">
      <button onclick="window.parent.print()" style="
        width:100%; padding:0.6rem 1rem; cursor:pointer; font-family:inherit;
        background:rgba(255,255,255,0.1); backdrop-filter:blur(10px);
        border:1px solid rgba(255,255,255,0.25); color:rgba(255,255,255,0.85);
        border-radius:0.5rem; font-size:0.94rem; font-weight:600;
        transition:background .2s;"
        onmouseover="this.style.background='rgba(255,255,255,0.18)'"
        onmouseout="this.style.background='rgba(255,255,255,0.1)'">
        🖨️ Imprimir / Guardar PDF
      </button>
    </div>
    """, height=55)

    st.markdown("<br><br><br>", unsafe_allow_html=True)

# ── Scroll-scrubbing suave (lerp + requestAnimationFrame) ─────────────────────
recipe_ready = "true" if st.session_state.recipe else "false"

components.html(f"""
<script>
(function() {{
  var RECIPE_READY = {recipe_ready};

  function setup() {{
    var doc   = window.parent.document;
    var video = doc.getElementById('chef-bg-video');
    if (!video) {{ setTimeout(setup, 300); return; }}

    // Asegura que los metadatos (duration) estén disponibles
    if (video.readyState < 1) video.load();
    if (!RECIPE_READY) return;

    // Detecta el contenedor con scroll de Streamlit
    var scrollEl =
        doc.querySelector('[data-testid="stMain"]') ||
        doc.querySelector('section.main') ||
        window.parent;

    var targetTime  = 0;
    var displayTime = 0;
    var animating   = false;
    var LERP        = 0.09;   // suavidad (0.05 = muy suave, 0.15 = más pegado)
    var THRESHOLD   = 0.018;  // segundos mínimos de diferencia para animar

    function lerp(a, b, t) {{ return a + (b - a) * t; }}

    function animate() {{
      var diff = targetTime - displayTime;
      if (Math.abs(diff) > THRESHOLD) {{
        displayTime = lerp(displayTime, targetTime, LERP);
        if (video.readyState >= 2 && video.duration) {{
          video.currentTime = displayTime;
        }}
        requestAnimationFrame(animate);
      }} else {{
        displayTime = targetTime;
        if (video.readyState >= 2 && video.duration) {{
          video.currentTime = displayTime;
        }}
        animating = false;
      }}
    }}

    function getProgress() {{
      var st, sh, ch;
      if (scrollEl === window.parent) {{
        st = window.parent.scrollY || 0;
        sh = doc.documentElement.scrollHeight;
        ch = window.parent.innerHeight;
      }} else {{
        st = scrollEl.scrollTop || 0;
        sh = scrollEl.scrollHeight;
        ch = scrollEl.clientHeight;
      }}
      var max = sh - ch;
      return max > 0 ? st / max : 0;
    }}

    function onScroll() {{
      var dur = video.duration;
      if (!dur || isNaN(dur)) return;
      targetTime = getProgress() * dur;
      if (!animating) {{
        animating = true;
        requestAnimationFrame(animate);
      }}
    }}

    // Limpia listener anterior para evitar duplicados en cada rerender
    if (window.parent._chefScrollEl && window.parent._chefScrollFn) {{
      window.parent._chefScrollEl.removeEventListener('scroll', window.parent._chefScrollFn);
    }}
    window.parent._chefScrollEl = scrollEl;
    window.parent._chefScrollFn = onScroll;
    (scrollEl === window.parent ? window.parent : scrollEl)
      .addEventListener('scroll', onScroll, {{ passive: true }});
  }}

  setTimeout(setup, 400);
}})();
</script>
""", height=0)

# ── Pie ────────────────────────────────────────────────────────────────────────
st.markdown(
    '<p style="color:rgba(255,255,255,.22);text-align:center;font-size:.7rem;margin-top:1rem;">'
    'Chef IA · Powered by Groq + LLaMA 3.3 · Gratis</p>',
    unsafe_allow_html=True
)
