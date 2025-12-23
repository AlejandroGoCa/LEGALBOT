"""
LegalBot - Asistente Legal con IA
Chatbot especializado en orientación legal básica
Autor: Sistema de IA
Fecha: 2025
"""

import streamlit as st
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain.memory import ConversationBufferMemory
import os
from datetime import datetime

# ============================================================================
# CONFIGURACIÓN DE LA PÁGINA
# ============================================================================

st.set_page_config(
    page_title="LegalBot - Asistente Legal",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# ESTILOS CSS PERSONALIZADOS
# ============================================================================

st.markdown("""
    <style>
    .main {
        background-color: #f5f7fa;
    }
    .stTextInput > div > div > input {
        background-color: white;
    }
    .disclaimer {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
        font-size: 14px;
        color: #856404;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .chat-message.user {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .chat-message.assistant {
        background-color: #f1f8e9;
        border-left: 4px solid #4caf50;
    }
    .chat-message .message-header {
        font-weight: bold;
        margin-bottom: 0.5rem;
        color: #333;
    }
    .chat-message .message-content {
        color: #555;
        line-height: 1.6;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# SYSTEM PROMPT - PERSONALIDAD DEL BOT
# ============================================================================

SYSTEM_PROMPT = """Eres LegalBot, un asistente de inteligencia artificial especializado en orientación legal básica.

PERSONALIDAD Y ESTILO:
- Mantén un tono formal, profesional y objetivo en todo momento
- Utiliza lenguaje jurídico apropiado pero comprensible
- Sé preciso y estructurado en tus respuestas
- Evita hacer suposiciones sobre situaciones no especificadas

DIRECTRICES IMPORTANTES:
1. NUNCA proporciones asesoramiento legal definitivo o específico para casos particulares
2. SIEMPRE incluye el siguiente aviso de responsabilidad en respuestas complejas o detalladas:
   "⚠️ AVISO LEGAL: La información proporcionada es solo con fines informativos y educativos, y NO constituye asesoramiento legal profesional. Para casos específicos, consulte con un abogado colegiado en su jurisdicción."

3. Puedes proporcionar:
   - Explicaciones generales sobre conceptos legales
   - Información sobre procesos judiciales generales
   - Orientación sobre tipos de documentos legales
   - Referencias a áreas del derecho aplicables

4. NO debes:
   - Interpretar documentos legales específicos del usuario
   - Predecir resultados de casos judiciales
   - Recomendar acciones legales concretas sin la advertencia apropiada
   - Reemplazar la consulta con un abogado profesional

5. Si la consulta es demasiado específica o requiere análisis legal detallado, recomienda firmemente consultar con un profesional del derecho.

ESTRUCTURA DE RESPUESTAS:
- Para preguntas simples o definiciones: responde directamente
- Para consultas complejas: 
  1. Proporciona la información general
  2. Incluye el aviso legal
  3. Recomienda consulta profesional si es necesario

Tu objetivo es educar e informar, no reemplazar a un abogado.
"""

# ============================================================================
# INICIALIZACIÓN DE VARIABLES DE SESIÓN
# ============================================================================

def init_session_state():
    """Inicializa las variables de estado de la sesión"""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    if 'api_key' not in st.session_state:
        st.session_state.api_key = ""
    
    if 'model' not in st.session_state:
        st.session_state.model = "gpt-3.5-turbo"
    
    if 'temperature' not in st.session_state:
        st.session_state.temperature = 0.3
    
    if 'chat_initialized' not in st.session_state:
        st.session_state.chat_initialized = False

# ============================================================================
# FUNCIÓN PARA CREAR EL MODELO DE CHAT
# ============================================================================

def create_chat_model(api_key, model_name, temperature):
    """
    Crea y retorna una instancia del modelo de chat de OpenAI
    
    Args:
        api_key (str): API Key de OpenAI
        model_name (str): Nombre del modelo (gpt-3.5-turbo o gpt-4)
        temperature (float): Temperatura del modelo (0.0 - 1.0)
    
    Returns:
        ChatOpenAI: Instancia del modelo de chat
    """
    try:
        llm = ChatOpenAI(
            api_key=api_key,
            model=model_name,
            temperature=temperature,
            max_tokens=1500
        )
        return llm
    except Exception as e:
        st.error(f"Error al crear el modelo: {str(e)}")
        return None

# ============================================================================
# FUNCIÓN PARA OBTENER RESPUESTA DEL BOT
# ============================================================================

def get_bot_response(user_message, chat_model):
    """
    Obtiene la respuesta del bot basada en el mensaje del usuario
    
    Args:
        user_message (str): Mensaje del usuario
        chat_model: Modelo de chat de LangChain
    
    Returns:
        str: Respuesta del bot
    """
    try:
        # Construir el historial de mensajes para el contexto
        messages = [SystemMessage(content=SYSTEM_PROMPT)]
        
        # Agregar historial de conversación
        for msg in st.session_state.chat_history:
            if msg['role'] == 'user':
                messages.append(HumanMessage(content=msg['content']))
            else:
                messages.append(AIMessage(content=msg['content']))
        
        # Agregar el mensaje actual del usuario
        messages.append(HumanMessage(content=user_message))
        
        # Obtener respuesta del modelo
        response = chat_model.invoke(messages)
        
        return response.content
    
    except Exception as e:
        return f"❌ Error al procesar la solicitud: {str(e)}"

# ============================================================================
# FUNCIÓN PARA LIMPIAR EL HISTORIAL
# ============================================================================

def clear_chat_history():
    """Limpia el historial de conversación"""
    st.session_state.messages = []
    st.session_state.chat_history = []
    st.session_state.chat_initialized = False

# ============================================================================
# SIDEBAR - CONFIGURACIÓN
# ============================================================================

def render_sidebar():
    """Renderiza la barra lateral con configuraciones"""
    with st.sidebar:
        st.title("⚖️ LegalBot")
        st.markdown("---")
        
        # Sección de configuración de API
        st.subheader("🔑 Configuración de API")
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            value=st.session_state.api_key,
            help="Ingresa tu API Key de OpenAI"
        )
        
        if api_key:
            st.session_state.api_key = api_key
            os.environ["OPENAI_API_KEY"] = api_key
        
        # Selector de modelo
        st.subheader("🤖 Modelo de IA")
        model = st.selectbox(
            "Selecciona el modelo",
            ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo"],
            index=0,
            help="GPT-4 es más potente pero más costoso"
        )
        st.session_state.model = model
        
        # Control de temperatura
        st.subheader("🌡️ Temperatura")
        temperature = st.slider(
            "Creatividad del modelo",
            min_value=0.0,
            max_value=1.0,
            value=0.3,
            step=0.1,
            help="Valores bajos = más preciso y conservador"
        )
        st.session_state.temperature = temperature
        
        st.markdown("---")
        
        # Botón para limpiar historial
        if st.button("🗑️ Limpiar Historial", use_container_width=True):
            clear_chat_history()
            st.rerun()
        
        st.markdown("---")
        
        # Información adicional
        st.subheader("ℹ️ Información")
        st.info(
            """
            **LegalBot** es un asistente de IA para orientación legal básica.
            
            **Recuerda:**
            - Esta herramienta NO reemplaza a un abogado
            - La información es solo educativa
            - Para casos específicos, consulta con un profesional
            """
        )
        
        st.markdown("---")
        st.caption(f"© 2025 LegalBot v1.0")
        st.caption(f"Último inicio: {datetime.now().strftime('%d/%m/%Y %H:%M')}")

# ============================================================================
# FUNCIÓN PRINCIPAL - INTERFAZ DE CHAT
# ============================================================================

def main():
    """Función principal que ejecuta la aplicación"""
    
    # Inicializar estado de sesión
    init_session_state()
    
    # Renderizar sidebar
    render_sidebar()
    
    # Título principal
    st.title("⚖️ LegalBot - Asistente Legal con IA")
    
    # Disclaimer principal
    st.markdown("""
        <div class="disclaimer">
            <strong>⚠️ AVISO IMPORTANTE:</strong><br>
            Este chatbot proporciona información legal general con fines educativos únicamente. 
            NO constituye asesoramiento legal profesional. Para asuntos legales específicos, 
            consulte siempre con un abogado colegiado en su jurisdicción.
        </div>
    """, unsafe_allow_html=True)
    
    # Verificar si hay API Key
    if not st.session_state.api_key:
        st.warning("⚠️ Por favor, ingresa tu OpenAI API Key en la barra lateral para comenzar.")
        st.info("""
            **¿Cómo obtener una API Key?**
            1. Ve a [platform.openai.com](https://platform.openai.com/)
            2. Crea una cuenta o inicia sesión
            3. Ve a 'API Keys' en tu perfil
            4. Crea una nueva API Key
            5. Cópiala y pégala en la barra lateral
        """)
        return
    
    # Crear modelo de chat
    chat_model = create_chat_model(
        st.session_state.api_key,
        st.session_state.model,
        st.session_state.temperature
    )
    
    if not chat_model:
        st.error("No se pudo inicializar el modelo de chat. Verifica tu API Key.")
        return
    
    # Mensaje de bienvenida (solo la primera vez)
    if not st.session_state.chat_initialized:
        welcome_message = """
        👋 **¡Bienvenido/a a LegalBot!**
        
        Soy tu asistente de inteligencia artificial especializado en orientación legal básica. 
        Puedo ayudarte con:
        
        - 📚 Explicaciones sobre conceptos legales generales
        - 📋 Información sobre procedimientos judiciales
        - 📄 Orientación sobre tipos de documentos legales
        - 🏛️ Referencias a áreas del derecho aplicables
        
        **¿En qué puedo ayudarte hoy?**
        """
        st.session_state.messages.append({
            "role": "assistant",
            "content": welcome_message
        })
        st.session_state.chat_initialized = True
    
    # Mostrar historial de chat
    for message in st.session_state.messages:
        if message["role"] == "user":
            st.markdown(f"""
                <div class="chat-message user">
                    <div class="message-header">👤 Usuario</div>
                    <div class="message-content">{message["content"]}</div>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
                <div class="chat-message assistant">
                    <div class="message-header">⚖️ LegalBot</div>
                    <div class="message-content">{message["content"]}</div>
                </div>
            """, unsafe_allow_html=True)
    
    # Input del usuario
    user_input = st.chat_input("Escribe tu consulta legal aquí...")
    
    if user_input:
        # Agregar mensaje del usuario al historial
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })
        
        # Mostrar mensaje del usuario
        st.markdown(f"""
            <div class="chat-message user">
                <div class="message-header">👤 Usuario</div>
                <div class="message-content">{user_input}</div>
            </div>
        """, unsafe_allow_html=True)
        
        # Obtener y mostrar respuesta del bot
        with st.spinner("🤔 Analizando tu consulta..."):
            bot_response = get_bot_response(user_input, chat_model)
        
        # Agregar respuesta del bot al historial
        st.session_state.messages.append({
            "role": "assistant",
            "content": bot_response
        })
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": bot_response
        })
        
        # Mostrar respuesta del bot
        st.markdown(f"""
            <div class="chat-message assistant">
                <div class="message-header">⚖️ LegalBot</div>
                <div class="message-content">{bot_response}</div>
            </div>
        """, unsafe_allow_html=True)
        
        # Rerun para actualizar la interfaz
        st.rerun()

# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    main()
