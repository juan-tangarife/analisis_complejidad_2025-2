"""
Interfaz Gráfica con Streamlit para el Analizador de Complejidades
Soporta algoritmos iterativos y recursivos
"""

import streamlit as st
from llm_integration import LLMIntegration
from main import analizar_algoritmo, Parser, ComplexityAnalyzer
from diagram_generator import DiagramGenerator
from recursion_analyzer import RecursionAnalyzer, analizar_algoritmo_recursivo
from dotenv import load_dotenv
import os
import time
import re

load_dotenv('env.env')
# ============================================================================
# INICIALIZACIÓN DEL LLM
# ============================================================================

if 'llm_service' not in st.session_state:
    try:
        # Inicializa el servicio LLM con el proveedor por defecto (Gemini)
        st.session_state.llm_service = LLMIntegration(provider="gemini")
    except Exception as e:
        # Esto manejará si la clave está ausente o hay un error de inicialización
        st.session_state.llm_service = None
        st.error(f"❌ Error al inicializar el LLM: {e}")

# ============================================================================
# CONFIGURACIÓN DE LA PÁGINA
# ============================================================================

st.set_page_config(
    page_title="Analizador de Complejidades",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado para estilo chatbot
st.markdown("""
<style>

    /* Colores dinámicos basados en el tema de Streamlit */
    :root {
        --bg: var(--background-color);
        --text: var(--text-color);
        --secondary-bg: rgba(255, 255, 255, 0.05);
        --code-bg: #1e1e1e;
        --code-text: #dcdcdc;
    }

    /* Ajuste automático según modo oscuro */
    @media (prefers-color-scheme: dark) {
        :root {
            --secondary-bg: rgba(255, 255, 255, 0.1);
            --code-bg: #0d1117;
            --code-text: #c9d1d9;
        }
    }

    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: var(--text);
        margin-bottom: 1rem;
    }

    .user-message {
        background-color: var(--secondary-bg);
        padding: 1rem;
        border-radius: 15px;
        margin: 10px 0;
        border-left: 5px solid #1976d2;
        color: var(--text);
    }

    .assistant-message {
        background-color: var(--secondary-bg);
        padding: 1rem;
        border-radius: 15px;
        margin: 10px 0;
        border-left: 5px solid #4caf50;
        color: var(--text);
    }

    .code-block {
        background-color: var(--code-bg);
        color: var(--code-text);
        padding: 1rem;
        border-radius: 10px;
        font-family: 'Courier New', monospace;
        margin: 10px 0;
        white-space: pre-wrap;
    }

    .complexity-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        margin: 5px;
        color: var(--text);
    }

    .badge-peor { background-color: rgba(255, 76, 76, 0.2); }
    .badge-mejor { background-color: rgba(76, 255, 100, 0.2); }
    .badge-promedio { background-color: rgba(76, 130, 255, 0.2); }

</style>
""", unsafe_allow_html=True)


# ============================================================================
# INICIALIZACIÓN DE SESSION STATE
# ============================================================================

if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'ejemplos' not in st.session_state:
    st.session_state.ejemplos = {
        '🔄 Iterativos': {
            'Lineal Simple': """begin
    suma ← 0
    for i ← 1 to n do
    begin
        suma ← suma + 1
    end
end""",
            'Cuadrático': """begin
    for i ← 1 to n do
    begin
        for j ← 1 to n do
        begin
            matriz[i][j] ← i * j
        end
    end
end""",
            'Logarítmico': """begin
    i ← 1
    while (i < n) do
    begin
        x ← x + 1
        i ← i * 2
    end
end""",
            'Búsqueda Binaria (Iterativa)': """begin
    izq ← 1
    der ← n
    while (izq <= der) do
    begin
        medio ← (izq + der) / 2
        if (A[medio] = x) then
        begin
            resultado ← medio
        end
        if (A[medio] < x) then
        begin
            izq ← medio + 1
        end
        else
        begin
            der ← medio - 1
        end
    end
end""",
            'Bubble Sort': """begin
    for i ← 1 to n do
    begin
        for j ← 1 to n do
        begin
            if (A[j] > A[j+1]) then
            begin
                temp ← A[j]
                A[j] ← A[j+1]
                A[j+1] ← temp
            end
        end
    end
end""",
            'Tres FOR Secuenciales': """begin
    for i ← 1 to n do
    begin
        x ← x + 1
    end
    
    for j ← 1 to n do
    begin
        y ← y + 1
    end
    
    for k ← 1 to n do
    begin
        z ← z + 1
    end
end"""
        },
        '♻️ Recursivos': {
            'Factorial': """procedure factorial(n)
begin
    if (n <= 1) then
    begin
        return 1
    end
    resultado ← n * call factorial(n - 1)
    return resultado
end""",
            'Fibonacci': """procedure fibonacci(n)
begin
    if (n <= 1) then
    begin
        return n
    end
    a ← call fibonacci(n - 1)
    b ← call fibonacci(n - 2)
    return a + b
end""",
            'Búsqueda Binaria (Recursiva)': """procedure busquedaBinaria(A[], izq, der, x)
begin
    if (izq > der) then
    begin
        return -1
    end
    medio ← (izq + der) / 2
    if (A[medio] = x) then
    begin
        return medio
    end
    if (A[medio] > x) then
    begin
        call busquedaBinaria(A, izq, medio - 1, x)
    end
    else
    begin
        call busquedaBinaria(A, medio + 1, der, x)
    end
end""",
            'Merge Sort': """procedure mergeSort(A[], izq, der)
begin
    if (izq < der) then
    begin
        medio ← (izq + der) / 2
        call mergeSort(A, izq, medio)
        call mergeSort(A, medio + 1, der)
        for i ← izq to der do
        begin
            temp[i] ← A[i]
        end
    end
end""",
            'Torres de Hanoi': """procedure hanoi(n, origen, destino, auxiliar)
begin
    if (n = 1) then
    begin
        mover ← 1
    end
    else
    begin
        call hanoi(n - 1, origen, auxiliar, destino)
        mover ← 1
        call hanoi(n - 1, auxiliar, destino, origen)
    end
end""",
            'Potencia Rápida': """procedure potencia(base, exponente)
begin
    if (exponente = 0) then
    begin
        return 1
    end
    if (exponente mod 2 = 0) then
    begin
        mitad ← call potencia(base, exponente / 2)
        return mitad * mitad
    end
    else
    begin
        mitad ← call potencia(base, (exponente - 1) / 2)
        return base * mitad * mitad
    end
end"""
        }
    }

# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def detectar_tipo_algoritmo(codigo: str) -> tuple:
    """
    Detecta si el código es iterativo o recursivo
    Returns: (tipo, nombre_procedimiento)
    """
    # Buscar definición de procedimiento
    match = re.search(r'procedure\s+(\w+)\s*\(', codigo, re.IGNORECASE)
    if match:
        nombre_proc = match.group(1)
        # Verificar si hay llamadas recursivas
        if re.search(rf'call\s+{nombre_proc}\s*\(', codigo, re.IGNORECASE):
            return ('recursivo', nombre_proc)
        else:
            return ('recursivo_sin_call', nombre_proc)
    
    # Si empieza con begin, es iterativo
    if codigo.strip().startswith('begin'):
        return ('iterativo', None)
    
    return ('desconocido', None)

def agregar_mensaje_usuario(codigo):
    """Agrega un mensaje del usuario al chat"""
    st.session_state.messages.append({
        'role': 'user',
        'content': codigo,
        'timestamp': time.time()
    })

def agregar_mensaje_asistente(analisis):
    """Agrega la respuesta del asistente al chat"""
    st.session_state.messages.append({
        'role': 'assistant',
        'content': analisis,
        'timestamp': time.time()
    })

def formatear_mensaje_usuario(codigo):
    """Formatea el mensaje del usuario"""
    return f"""
    <div class="user-message">
        <strong>Tu pseudocódigo:</strong>
        <div class="code-block">{codigo}</div>
    </div>
    """

def formatear_mensaje_asistente(analisis, tipo='iterativo'):
    """Formatea el mensaje del asistente con el análisis"""
    html = """
    <div class="assistant-message">
        <strong>Análisis de Complejidad:</strong><br><br>
    """
    
    if tipo == 'iterativo':
        # Badges de complejidad para iterativos
        html += f"""
            Peor Caso: {analisis['peor_caso']}
            Mejor Caso: {analisis['mejor_caso']}
            Caso Promedio: {analisis['caso_promedio']}
        """
    else:
        # Para recursivos
        html += f"""
            Complejidad: {analisis.get('complexity', 'N/A')}
            Recurrencia: {analisis.get('recurrence_relation', 'N/A')}
        """
    return html

def generar_analisis_detallado(analisis, pseudocodigo, tipo='iterativo'):
    """Genera un análisis detallado para mostrar"""
    st.markdown("### 📊 Análisis Detallado")
    
    if tipo == 'iterativo':
        st.markdown("#### Paso a Paso")
        
        for i, paso in enumerate(analisis['pasos'], 1):
            with st.expander(f"Paso {i}: {paso['tipo']} (Línea {paso['linea']})"):
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.markdown(f"**Complejidad:** `{paso['complejidad']}`")
                    st.markdown(f"**Profundidad:** {paso['profundidad']}")
                
                with col2:
                    st.markdown(f"**Código:**")
                    st.code(paso['codigo'], language='text')
                    st.markdown(f"**Explicación:** {paso['explicacion']}")
    
    else:
        # Para recursivos - Paso a Paso
        st.markdown("#### 🔄 Análisis Paso a Paso")
        
        if 'pasos' in analisis and analisis['pasos']:
            for i, paso in enumerate(analisis['pasos'], 1):
                tipo_paso = paso.get('tipo', 'Paso')
                
                with st.expander(f"Paso {i}: {tipo_paso}", expanded=(i == 1)):
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        st.markdown(f"**Complejidad:** `{paso.get('complejidad', 'N/A')}`")
                        if 'linea' in paso:
                            st.markdown(f"**Línea:** {paso['linea']}")
                    
                    with col2:
                        st.markdown(f"**Código:**")
                        st.code(paso.get('codigo', ''), language='text')
                        st.markdown(f"**Explicación:**")
                        st.write(paso.get('explicacion', ''))
                    
                    # Si tiene detalles (pasos del trabajo no recursivo)
                    if 'detalles' in paso:
                        detalles = paso['detalles']
                        
                        # Caso 1: Lista de diccionarios (pasos iterativos)
                        if isinstance(detalles, list) and detalles and isinstance(detalles[0], dict):
                            st.markdown("---")
                            st.markdown("**📋 Desglose del Trabajo:**")
                            
                            for sub_paso in detalles:
                                es_recursiva = sub_paso.get('es_recursiva', False)
                                icono = "⚠️" if es_recursiva else "  "
                                linea = sub_paso.get('linea', '?')
                                profundidad = sub_paso.get('profundidad', 0)
                                indent = "  " * profundidad
                                
                                # Usar colores diferentes para recursivas
                                if es_recursiva:
                                    st.warning(f"{indent}{icono} **Línea {linea}:** {sub_paso['tipo']}")
                                else:
                                    st.info(f"{indent}**Línea {linea}:** {sub_paso['tipo']}")
                                
                                st.code(sub_paso.get('codigo', ''), language='text')
                                st.caption(f"Complejidad: {sub_paso.get('complejidad', 'N/A')}")
                                st.caption(sub_paso.get('explicacion', ''))
                                st.markdown("")
                        
                        # Caso 2: Diccionario simple
                        elif isinstance(detalles, dict):
                            st.markdown("---")
                            st.markdown("**📊 Parámetros:**")
                            for key, val in detalles.items():
                                st.markdown(f"- **{key}:** `{val}`")
                        
                        # Caso 3: Lista de strings
                        elif isinstance(detalles, list):
                            st.markdown("---")
                            for detalle in detalles:
                                st.markdown(f"- {detalle}")
        else:
            st.info("No hay pasos detallados disponibles")

def generar_visualizaciones(analisis, pseudocodigo):
    """Genera diagramas y visualizaciones"""
    try:
        parser = Parser(pseudocodigo)
        ast = parser.parse()
        diagrams = DiagramGenerator()
        
        st.markdown("### 🎨 Visualizaciones")

        arbol = diagrams.generar_arbol_ejecucion(ast, analisis['pasos'])
        st.code(arbol, language='text')
    
    except Exception as e:
        st.warning(f"No se pudieron generar las visualizaciones: {e}")

# ============================================================================
# SIDEBAR - MENÚ Y EJEMPLOS
# ============================================================================

with st.sidebar:
    st.markdown("## 🎯 Menú de Opciones")
    
    st.markdown("---")
    
    # Botón para limpiar chat
    if st.button("🗑️ Limpiar Conversación", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.markdown("---")
    # Ejemplos predefinidos
    st.markdown("## 📚 Ejemplos Rápidos")
    
    # Tabs para categorías
    tab_iter, tab_recur = st.tabs(["🔄 Iterativos", "♻️ Recursivos"])
    
    with tab_iter:
        st.markdown("**Algoritmos Iterativos:**")
        for nombre, codigo in st.session_state.ejemplos['🔄 Iterativos'].items():
            if st.button(f"📌 {nombre}", key=f"iter_{nombre}", use_container_width=True):
                agregar_mensaje_usuario(codigo)
                
                with st.spinner('🔄 Analizando...'):
                    time.sleep(0.5)
                    analisis = analizar_algoritmo(codigo, mostrar_reporte=False)
                    analisis['tipo'] = 'iterativo'
                    agregar_mensaje_asistente(analisis)
                
                st.rerun()
    
    with tab_recur:
        st.markdown("**Algoritmos Recursivos:**")
        for nombre, codigo in st.session_state.ejemplos['♻️ Recursivos'].items():
            if st.button(f"♻️ {nombre}", key=f"recur_{nombre}", use_container_width=True):
                agregar_mensaje_usuario(codigo)
                
                with st.spinner('🔄 Analizando recursión...'):
                    time.sleep(0.5)
                    
                    # Extraer nombre del procedimiento
                    match = re.search(r'procedure\s+(\w+)\s*\(', codigo)
                    if match:
                        proc_name = match.group(1)
                        try:
                            analisis = analizar_algoritmo_recursivo(codigo, proc_name)
                            analisis['tipo'] = 'recursivo'
                            agregar_mensaje_asistente(analisis)
                        except Exception as e:
                            st.error(f"Error: {e}")
                    else:
                        st.error("No se pudo detectar el nombre del procedimiento")
                
                st.rerun()
    
    st.markdown("---")
    
    # Información
    st.markdown("## ℹ️ Información")
    st.markdown("""
    **Analizador de Complejidades**
    
    Este sistema analiza algoritmos en pseudocódigo y determina su complejidad computacional.
    
    **Soporta:**
    - Ciclos: `for`, `while`, `repeat`
    - Condicionales: `if-then-else`
    - Asignaciones con `←`
    - Arreglos y estructuras
    - **Recursión:** `procedure` y `call`
    
    **Notaciones:**
    - **O**: Peor caso
    - **Ω**: Mejor caso
    - **Θ**: Caso promedio
    
    **Métodos de Recursión:**
    - Teorema Maestro
    - Sustitución/Iteración
    - Árbol de Recursión
    """)

# ============================================================================
# ÁREA PRINCIPAL - CHAT
# ============================================================================

# Header
st.markdown('<div class="main-header">🧮 Analizador de Complejidades</div>', unsafe_allow_html=True)
st.markdown("### 💬 Chat con el Analizador")
st.markdown("Escribe o pega tu pseudocódigo y presiona **Analizar** para obtener su complejidad.")

# Mostrar historial de mensajes
if st.session_state.messages:
    st.markdown("---")
    for msg in st.session_state.messages:
        if msg['role'] == 'user':
            st.markdown(formatear_mensaje_usuario(msg['content']), unsafe_allow_html=True)
        else:
            tipo = msg['content'].get('tipo', 'iterativo')
            st.markdown(formatear_mensaje_asistente(msg['content'], tipo), unsafe_allow_html=True)
            
            # Mostrar análisis detallado del último mensaje
            if msg == st.session_state.messages[-1]:
                with st.expander("🔍 Ver Análisis Completo", expanded=False):
                    # Obtener el pseudocódigo del mensaje anterior
                    pseudocodigo_actual = st.session_state.messages[-2]['content']
                    
                    # Tabs para organizar información
                    if tipo == 'iterativo':
                        tab1, tab2, tab3 = st.tabs(["📋 Paso a Paso", "🎨 Visualizaciones", "💾 Exportar"])
                        
                        with tab1:
                            generar_analisis_detallado(msg['content'], pseudocodigo_actual, tipo)
                        
                        with tab2:
                            generar_visualizaciones(msg['content'], pseudocodigo_actual)
                        
                        with tab3:
                            st.markdown("### 💾 Exportar Resultados")
                            
                            from main import ReportGenerator
                            reporte = ReportGenerator.generate_console_report(
                                msg['content'], 
                                pseudocodigo_actual
                            )
                            
                            st.download_button(
                                label="📥 Descargar Reporte Completo",
                                data=reporte,
                                file_name="analisis_complejidad.txt",
                                mime="text/plain",
                                use_container_width=True
                            )
                            
                            st.code(reporte, language='text')
                    
                    else:
                        # Para recursivos - NUEVA ESTRUCTURA CON 4 TABS
                        tab1, tab2, tab3, tab4 = st.tabs([
                            "📋 Paso a Paso", 
                            "📈 Complejidades", 
                            "🌳 Árbol de Recursión", 
                            "💾 Exportar"
                        ])
                        
                        with tab1:
                            # Análisis paso a paso detallado
                            generar_analisis_detallado(msg['content'], pseudocodigo_actual, tipo)
                        
                        with tab2:
                            # Resumen de complejidades
                            st.markdown("### 📊 Resumen de Complejidad")
                            
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.metric(
                                    label="Complejidad Final",
                                    value=msg['content'].get('complexity', 'N/A')
                                )
                                
                                st.markdown("#### 🔢 Parámetros")
                                st.write(f"- **a (llamadas recursivas):** {msg['content'].get('a', 'N/A')}")
                                st.write(f"- **b (factor de división):** {msg['content'].get('b', 'N/A')}")
                                st.write(f"- **f(n) (trabajo no recursivo):** {msg['content'].get('f_n', 'N/A')}")
                            
                            with col2:
                                st.markdown("#### 📐 Relación de Recurrencia")
                                st.code(msg['content'].get('recurrence_relation', 'N/A'), language='text')
                                
                                st.markdown("#### 🎯 Método Aplicado")
                                explicacion = msg['content'].get('master_theorem_explanation', '')
                                
                                # Detectar qué método se usó
                                if 'Teorema Maestro' in explicacion:
                                    st.info("**Método:** Teorema Maestro")
                                elif 'Decremento' in explicacion or 'Sustitución' in explicacion:
                                    st.info("**Método:** Sustitución/Iteración")
                                else:
                                    st.info("**Método:** Análisis de Recurrencia")
                            
                            # Explicación completa
                            st.markdown("---")
                            st.markdown("#### 📝 Explicación Completa")
                            st.text(explicacion)
                        
                        with tab3:
                            # Árbol de recursión
                            st.markdown("### 🌳 Árbol de Recursión")
                            
                            # Crear sub-tabs para diferentes visualizaciones
                            subtab1, subtab2 = st.tabs(["🎨 Diagrama Interactivo", "📝 Representación ASCII"])
                            
                            with subtab1:
                                st.markdown("#### Visualización Interactiva")
                                # Renderizar Graphviz
                                st.graphviz_chart(msg['content']['recursion_tree_graphviz'])
                                

                                st.markdown("---")
                                st.markdown("#### 💡 Interpretación del Árbol")

                                col1, col2, col3 = st.columns(3)

                                with col1:
                                    st.success("🟢 **Nodo Raíz**")
                                    st.caption("Problema original")

                                with col2:
                                    st.info("🔵 **Nodos Intermedios**")
                                    st.caption("Subproblemas")

                                with col3:
                                    st.warning("🟠 **Nodos Hoja**")
                                    st.caption("Caso base")

                            
                            with subtab2:
                                if 'recursion_tree' in msg['content']:
                                    st.markdown("#### Representación en Texto")
                                    st.code(msg['content']['recursion_tree'], language='text')
                                else:
                                    st.warning("No se generó el árbol ASCII")
                        
                        with tab4:
                            # Exportar
                            st.markdown("### 💾 Exportar Resultados")
                            
                            # Generar reporte mejorado para recursivos
                            reporte = f"""
{'='*80}
ANÁLISIS DE ALGORITMO RECURSIVO
{'='*80}

PSEUDOCÓDIGO:
{'-'*80}
{pseudocodigo_actual}
{'-'*80}

COMPLEJIDAD FINAL:
{msg['content'].get('complexity', 'N/A')}

RELACIÓN DE RECURRENCIA:
{msg['content'].get('recurrence_relation', 'N/A')}

PARÁMETROS:
a (llamadas recursivas):    {msg['content'].get('a', 'N/A')}
b (factor de división):     {msg['content'].get('b', 'N/A')}
f(n) (trabajo no recursivo): {msg['content'].get('f_n', 'N/A')}

{'-'*80}
MÉTODO DE RESOLUCIÓN:
{'-'*80}
{msg['content'].get('master_theorem_explanation', 'N/A')}

{'-'*80}
ÁRBOL DE RECURSIÓN:
{'-'*80}
{msg['content'].get('recursion_tree', 'N/A')}

{'='*80}
ANÁLISIS PASO A PASO:
{'='*80}
"""
                            # Agregar pasos al reporte
                            if 'pasos' in msg['content']:
                                for i, paso in enumerate(msg['content']['pasos'], 1):
                                    reporte += f"\nPaso {i}: {paso.get('tipo', 'N/A')}\n"
                                    reporte += f"  Código: {paso.get('codigo', 'N/A')}\n"
                                    reporte += f"  Complejidad: {paso.get('complejidad', 'N/A')}\n"
                                    reporte += f"  Explicación: {paso.get('explicacion', 'N/A')}\n"
                            
                            reporte += f"\n{'='*80}\n"
                            
                            # Botones de descarga
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.download_button(
                                    label="📥 Descargar Reporte TXT",
                                    data=reporte,
                                    file_name="analisis_recursion.txt",
                                    mime="text/plain",
                                    use_container_width=True
                                )
                            
                            with col2:
                                # Opción para copiar al portapapeles
                                if st.button("📋 Copiar al Portapapeles", use_container_width=True):
                                    st.code(reporte, language='text')
                                    st.success("✅ Puedes copiar el texto de arriba")
                            
                            # Preview del reporte
                            st.markdown("---")
                            st.markdown("#### Vista Previa del Reporte")
                            st.code(reporte, language='text')

# ============================================================================
# INPUT ÁREA - ENTRADA DE CÓDIGO
# ============================================================================

st.markdown("---")
st.markdown("### ✍️ Ingresa tu Pseudocódigo")

col1, col2 = st.columns([4, 1])

with col1:
    codigo_input = st.text_area(
        "Escribe o pega tu pseudocódigo aquí:",
        height=200,
        value=st.session_state.get('codigo_ingresado', ''), # Mantiene el valor en la caja
        key='main_code_input', # Clave para el widget de Streamlit
        placeholder="""begin
    for i ← 1 to n do
    begin
        suma ← suma + 1
    end
end""",
        label_visibility="collapsed"
    )

st.session_state['codigo_ingresado'] = codigo_input

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    
    if st.button("🚀 Analizar", use_container_width=True, type="primary"):
        if codigo_input.strip():
            agregar_mensaje_usuario(codigo_input)
            
            # Detectar tipo de algoritmo
            tipo_algo, proc_name = detectar_tipo_algoritmo(codigo_input)
            
            with st.spinner('🔄 Analizando tu algoritmo...'):
                time.sleep(0.8)
                try:
                    if tipo_algo == 'recursivo' and proc_name:
                        # Analizar recursivo
                        inicio = time.time()
                        analisis = analizar_algoritmo_recursivo(codigo_input, proc_name)
                        fin = time.time()
                        print(f"Análisis recursivo en {fin - inicio} segundos")
                        analisis['tipo'] = 'recursivo'
                        agregar_mensaje_asistente(analisis)
                    elif tipo_algo == 'recursivo_sin_call':
                        st.warning(f"⚠️ Se detectó un procedimiento '{proc_name}' pero no parece tener llamadas recursivas.")
                        # Intentar analizar como iterativo
                        inicio = time.time()
                        analisis = analizar_algoritmo(codigo_input, mostrar_reporte=False)
                        fin = time.time()
                        print(f"Análisis iterativo en {fin - inicio} segundos")
                        analisis['tipo'] = 'iterativo'
                        agregar_mensaje_asistente(analisis)
                    else:
                        # Analizar iterativo
                        inicio = time.perf_counter()
                        analisis = analizar_algoritmo(codigo_input, mostrar_reporte=False)
                        fin = time.perf_counter()
                        print(f"Análisis iterativo en {fin - inicio} segundos")
                        analisis['tipo'] = 'iterativo'
                        agregar_mensaje_asistente(analisis)
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error al analizar: {str(e)}")
                    st.error("Verifica que tu pseudocódigo siga la sintaxis correcta.")
        else:
            st.warning("⚠️ Por favor ingresa un pseudocódigo para analizar")

# ============================================================================
# SECCIÓN DE INTEGRACIÓN CON LLM
# ============================================================================

st.markdown("---")
st.markdown("## Asistente de Análisis (LLM)")

# Verifica si el servicio LLM fue inicializado correctamente
if st.session_state.llm_service is None or st.session_state.llm_service.client is None:
    st.warning("⚠️ El servicio LLM no está activo. Verifica tu clave API o el nombre del modelo en llm_integration.py")
else:
    llm: LLMIntegration = st.session_state.llm_service
    
    # Crea las pestañas de funcionalidad
    tab_complejidad, tab_traduccion = st.tabs([
        "📊 Análisis de Complejidad (LLM)", 
        "📝 Traducción"
    ])

    # ---------------------------------------------------
    # PESTAÑA 1: Análisis de Complejidad (Comparación)
    # ---------------------------------------------------
    with tab_complejidad:
        st.markdown("### 🔍 Comparación de Complejidad con Gemini")
        st.info("Utiliza Gemini para obtener su análisis de complejidad en notación O, Ω y Θ, y compáralo con el resultado de tu analizador.")
        
        # Necesitamos el pseudocódigo que se está analizando
        current_code = st.session_state.get('codigo_ingresado', '')
        
        if current_code:
            st.code(current_code, language='python') # Muestra el código a analizar
            
            # ✅ BOTONES EN DOS COLUMNAS
            col1, col2 = st.columns(2)
            
            with col1:
                btn_complejidad = st.button("🚀 Análisis de Complejidad", use_container_width=True, key='btn_validar_llm')
            
            with col2:
                btn_diagrama = st.button("🌳 Generar Diagrama", use_container_width=True, key='btn_llm_diagrama')
            
            # ✅ EJECUTAR AMBOS SI SE PRESIONA CUALQUIERA
            if btn_complejidad or btn_diagrama:
                if current_code.strip():
                    # Contenedores para las respuestas
                    resultado_complejidad = None
                    resultado_diagrama = None
                    
                    with st.spinner("⏳ Procesando con Gemini..."):
                        try:
                            # Ejecutar análisis de complejidad
                            if btn_complejidad:
                                analisis_previo = st.session_state.get('analisis_complejidad', {})
                                if isinstance(analisis_previo, str):
                                    analisis_previo = {}

                                inicio = time.perf_counter()    
                                resultado_complejidad = llm.validar_analisis_complejidad(
                                    pseudocodigo=current_code, 
                                    analisis=analisis_previo
                                )
                                fin = time.perf_counter()
                                print(f"Análisis LLM en {fin - inicio} segundos")
                            
                            # Ejecutar generación de diagrama
                            if btn_diagrama:
                                resultado_diagrama = llm.generar_diagrama_seguimiento(current_code)
                        
                        except Exception as e:
                            st.error(f"❌ Error durante la petición al LLM: {str(e)}")
                    
                    # ✅ MOSTRAR AMBOS RESULTADOS JUNTOS
                    # Dividir en dos columnas para las respuestas
                    col_result1, col_result2 = st.columns(2)
                    
                    # COLUMNA 1: Análisis de Complejidad
                    with col_result1:
                        if resultado_complejidad:
                            st.markdown("### 📊 Análisis de Complejidad")
                            
                            if not resultado_complejidad.get('validado', False):
                                st.error(f"❌ {resultado_complejidad.get('mensaje', resultado_complejidad.get('error', 'Error desconocido'))}")
                                if resultado_complejidad.get('respuesta_cruda'):
                                    with st.expander("Ver respuesta cruda"):
                                        st.code(resultado_complejidad['respuesta_cruda'], language='json')
                            else:
                                st.success("✅ Análisis completado")
                                
                                st.markdown(f"**Peor Caso (O):** `{resultado_complejidad.get('peor_caso_sugerido', 'N/A')}`")
                                st.markdown(f"**Mejor Caso (Ω):** `{resultado_complejidad.get('mejor_caso_sugerido', 'N/A')}`")
                                st.markdown(f"**Caso Promedio (Θ):** `{resultado_complejidad.get('caso_promedio_sugerido', 'N/A')}`")
                                
                                with st.expander("📝 Ver Justificación"):
                                    st.markdown(resultado_complejidad.get('justificacion', 'No disponible'))
                                
                                errores = resultado_complejidad.get('errores', [])
                                if errores:
                                    st.warning("⚠️ Discrepancias detectadas:")
                                    for error in errores:
                                        st.markdown(f"- {error}")
                                
                                st.markdown(f"**Técnica:** {resultado_complejidad.get('tecnica', 'N/A')}")
                    
                    # COLUMNA 2: Diagrama
                    with col_result2:
                        if resultado_diagrama:
                            st.markdown("### 🌳 Diagrama de Flujo")
                            
                            if resultado_diagrama.get('validado') == False:
                                st.error(f"❌ {resultado_diagrama.get('mensaje', 'Error desconocido')}")
                                if resultado_diagrama.get('respuesta_cruda'):
                                    with st.expander("Ver respuesta cruda"):
                                        st.code(resultado_diagrama['respuesta_cruda'])
                            else:
                                st.success("✅ Diagrama generado")
                                
                                dot_code = resultado_diagrama['dot_code']
                                st.graphviz_chart(dot_code)
                                
                                if resultado_diagrama.get('is_recursive'):
                                    st.info("🔄 Algoritmo recursivo")
                else:
                    st.warning("⚠️ No hay pseudocódigo ingresado.")
        else:
            st.warning("⚠️ Ingresa un algoritmo en la sección principal para poder analizarlo.")

    # ---------------------------------------------------
    # PESTAÑA 2: Traducción y Explicación
    # ---------------------------------------------------
    with tab_traduccion:
        st.markdown("### 📝 Traducción y Explicación Detallada")
        
        # Campo para ingresar una descripción para traducir
        desc = st.text_area("Descripción de Algoritmo para Traducir (ej: 'Función que ordena una lista con Quicksort')", key='llm_desc_traduccion', height=100)
        
        col_trad, col_expl = st.columns(2)
        
        with col_trad:
            if st.button("📝 Traducir a Pseudocódigo", use_container_width=True, key='btn_traducir'):
                if desc.strip():
                    with st.spinner("⏳ Traduciendo..."):
                        try:
                            codigo_traducido = llm.traducir_lenguaje_natural_a_pseudocodigo(desc)
                            st.success("✅ Traducción exitosa")
                            st.code(codigo_traducido, language='python')
                        except Exception as e:
                            st.error(f"❌ Error en la traducción: {e}")
                else:
                    st.warning("Escribe una descripción para traducir.")

        with col_expl:
            if st.button("📚 Generar Explicación Detallada (del código principal)", use_container_width=True, key='btn_explicar'):
                code_to_explain = st.session_state.get('codigo_ingresado', '')
                if code_to_explain.strip():
                    with st.spinner("⏳ Generando explicación..."):
                        try:
                            explicacion = llm.generar_explicacion_detallada(code_to_explain)
                            st.success("✅ Explicación generada")
                            st.markdown(explicacion)
                        except Exception as e:
                            st.error(f"❌ Error al generar explicación: {e}")
                else:
                    st.warning("Ingresa un código en la sección principal para explicar.")
# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 20px;">
    <p><strong>Analizador de Complejidades</strong> - Proyecto de Análisis y Diseño de Algoritmos</p>
</div>
""", unsafe_allow_html=True)