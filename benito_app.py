import streamlit as st
from groq import Groq
from ddgs import DDGS
from urllib.parse import quote
import time

st.set_page_config(page_title="Benito AI", page_icon="🤖", layout="centered")
st.title("Benito AI")

# Lee tu clave de forma segura desde los Secrets de Streamlit
GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
cliente_groq = Groq(api_key=GROQ_API_KEY.strip())

if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {"role": "assistant", "content": "¡Qué onda! Ya estoy listo en tu iPhone. ¿Qué hacemos hoy?"}
    ]

for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "imagen" in msg:
            st.image(msg["imagen"])

if prompt := st.chat_input("Escribe o pide una imagen a Benito..."):
    st.session_state.mensajes.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        texto_lower = prompt.lower()
        
        if any(d in texto_lower for d in ["genera una imagen", "crea una imagen", "dibuja ", "genera imagen", "crea imagen"]):
            with st.spinner("Dibujando..."):
                mejora = cliente_groq.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=[
                        {"role": "system", "content": "Translate to a short detailed English image prompt (max 25 words). Return ONLY the English prompt."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=80
                )
                prompt_en = mejora.choices[0].message.content.strip()
                servidor = "https://" + "image." + "pollinations.ai" + "/prompt/"
                url_img = servidor + quote(prompt_en) + f"?width=768&height=768&seed={int(time.time())}&nologo=true"
                st.image(url_img)
                st.session_state.mensajes.append({"role": "assistant", "content": "¡Listo! Aquí tienes tu imagen:", "imagen": url_img})
        else:
            contexto = ""
            if any(p in texto_lower for p in ["hoy", "noticia", "actual", "precio", "quién", "pelicanger", "gta", "busca"]):
                try:
                    res = list(DDGS().text(prompt, region="es-es", max_results=3))
                    if res:
                        contexto = "\n[Datos web: " + " | ".join([f"{r['title']}: {r['body']}" for r in res])[:900] + "]"
                except:
                    pass

            historial_api = [{"role": "system", "content": "Eres Benito, el asistente personal y amigo de Andrés en Costa Rica. Habla natural, cercano y directo."}]
            historial_api += [{"role": m["role"], "content": m["content"]} for m in st.session_state.mensajes[-8:]]
            historial_api[-1]["content"] += contexto

            chat = cliente_groq.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=historial_api,
                temperature=0.75,
                max_tokens=1200
            )
            respuesta = chat.choices[0].message.content
            st.markdown(respuesta)
            st.session_state.mensajes.append({"role": "assistant", "content": respuesta})
            )
            respuesta = chat.choices[0].message.content
            st.markdown(respuesta)
            st.session_state.mensajes.append({"role": "assistant", "content": respuesta})
