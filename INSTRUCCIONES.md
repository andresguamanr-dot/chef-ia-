# 🍳 Chef IA — Instrucciones de instalación

## Paso 1 · Obtén tu API key (completamente gratis)

1. Ve a https://console.groq.com
2. Crea una cuenta gratuita (no necesitas tarjeta)
3. En el menú izquierdo haz clic en **"API Keys"**
4. Haz clic en **"Create API Key"**
5. Copia la clave que empieza por `gsk_...`

No necesitas tarjeta de crédito. Es 100% gratuito.

---

## Paso 2 · Instala Python (si no lo tienes)

1. Ve a https://www.python.org/downloads/
2. Descarga la última versión para Mac
3. Instálala siguiendo los pasos del instalador

---

## Paso 3 · Instala las dependencias

Abre la app **Terminal** de tu Mac
(búscala con Spotlight: ⌘ + Espacio, escribe "Terminal")

Copia y pega este comando y pulsa Enter:

```
cd ~/Desktop/chef-ia-app && pip3 install -r requirements.txt
```

Espera a que termine (puede tardar 1-2 minutos).

---

## Paso 4 · Arranca la app

En la misma Terminal, escribe:

```
streamlit run app.py
```

Se abrirá automáticamente tu navegador con la app.

---

## Paso 5 · Usa la app

1. En el panel izquierdo, pega tu **API key de Google**
2. Escribe los ingredientes que tienes
3. Elige el número de personas y preferencias
4. Haz clic en **"Crear mi receta"** ¡y listo!

---

## Para cerrar la app
En la Terminal, pulsa **Ctrl + C**

## Para volver a abrirla otro día
Abre Terminal y escribe:
```
streamlit run ~/Desktop/chef-ia-app/app.py
```
