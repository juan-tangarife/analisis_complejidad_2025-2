"""
Módulo de Integración con LLMs (Gemini, Claude, ChatGPT)
Funcionalidades:
1. Traducción de lenguaje natural a pseudocódigo
2. Validación de análisis de complejidad
3. Explicaciones detalladas del algoritmo
4. Generación de diagramas y documentación
5. Sugerencias de optimización
"""

import json
import os
from typing import Dict, Optional, List
import re
from dotenv import load_dotenv

load_dotenv('env.env')

class LLMIntegration:
    """
    Clase para integrar el analizador con modelos de lenguaje
    Soporta: Gemini (Google)
    """
    
    def __init__(self, provider: str = "gemini", api_key: Optional[str] = None, modo_conciso: bool = True):
        """
        Inicializa la integración con el LLM
        
        Args:
            provider: "gemini"
            api_key: API key (si no se provee, se busca en variables de entorno)
        """
        self.provider = provider.lower()
        self.api_key = api_key or self._get_api_key()
        self.client = None
        self.model = None
        self.modo_conciso = modo_conciso
        
        if self.api_key:
            self._initialize_client()
        else:
            print(f"⚠️ No se encontró API key para {provider}")
            print(f"   Configura la variable de entorno: {self._get_env_var_name()}")
    
    def _get_api_key(self) -> Optional[str]:
        """
        Obtiene la API key desde variables de entorno o archivo .env
        Prioridad: 1. Variable de entorno, 2. Archivo .env
        """
        env_vars = {
            "gemini": "GEMINI_API_KEY",
        }
        
        var_name = env_vars.get(self.provider, "")
        api_key = os.getenv(var_name)
        
        if api_key:
            print(f"✅ API Key cargada desde {'variables de entorno' if not load_dotenv() else 'archivo .env'}")
        
        return api_key
    
    def _get_env_var_name(self) -> str:
        """Retorna el nombre de la variable de entorno"""
        env_vars = {
            "gemini": "GEMINI_API_KEY",
        }
        return env_vars.get(self.provider, "")
    
    def _initialize_client(self):
        """Inicializa el cliente del LLM"""
        try:
            if self.provider == "gemini":
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.client = genai
                self.model = genai.GenerativeModel('models/gemini-2.5-flash')
                print(f"✅ Cliente Gemini inicializado correctamente")
                
        except ImportError as e:
            print(f"⚠️ Error: No se pudo importar la librería para {self.provider}")
            print(f"  Instala con: pip install {self._get_package_name()}")
            self.client = None
        except Exception as e:
            print(f"⚠️ Error al inicializar cliente: {e}")
            self.client = None
    
    def _get_package_name(self) -> str:
        """Retorna el nombre del paquete a instalar"""
        packages = {
            "gemini": "google-generativeai"
        }
        return packages.get(self.provider, "")
    
    def _llamar_llm(self, prompt: str, max_tokens: int = 2000) -> str:
        """
        Método unificado para llamar a cualquier LLM
        
        Args:
            prompt: El prompt a enviar
            max_tokens: Máximo de tokens en la respuesta
            
        Returns:
            Respuesta del LLM como string
        """
        if not self.client:
            return "❌ No hay conexión con LLM configurada"
        
        try:
            if self.provider == "gemini":
                response = self.model.generate_content(prompt)
                return response.text
                
            elif self.provider == "claude":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
                
            elif self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content
                
        except Exception as e:
            return f"❌ Error al llamar a {self.provider}: {str(e)}"
    
    def traducir_lenguaje_natural_a_pseudocodigo(self, descripcion: str) -> str:
        """
        Traduce una descripción en lenguaje natural a pseudocódigo estructurado
        
        Args:
            descripcion: Descripción del algoritmo en lenguaje natural
        
        Returns:
            Pseudocódigo en el formato especificado
        
        Ejemplo:
            >>> llm = LLMIntegration("gemini")
            >>> desc = "Crear un algoritmo que encuentre el máximo en un arreglo"
            >>> codigo = llm.traducir_lenguaje_natural_a_pseudocodigo(desc)
        """
        prompt = f"""
Eres un experto en diseño de algoritmos. Traduce la siguiente descripción a pseudocódigo usando EXCLUSIVAMENTE la sintaxis detallada a continuación.

**SINTAXIS ESTRICTA GENERAL:**
- Asignaciones: `variable ← valor`
- Ciclos FOR: `for variable ← inicio to limite do`
- Ciclos WHILE: `while (condicion) do`
- Ciclos REPEAT: `repeat ... until (condicion)`
- Condicionales: `if (condicion) then ... else ...`
- Bloques: `begin ... end`
- Comentarios: `► texto`
- Procedimientos: `procedure nombre(parametros)`
- Llamadas: `call procedimiento(args)`
- Retorno: `return valor`

**SINTAXIS ESTRICTA PARA GRAFOS (Graph G):**
- **Declaración:** `Graph G` (Opcional, usar si es necesario)
- **Número de Nodos:** `G.n`
- **Lista de Adyacencia/Vecinos:** `G.adj[v]` (Retorna la lista de vecinos del nodo v)
- **Iteración sobre Vecinos:** `for each u in G.adj[v] do` (Itera sobre todos los vecinos 'u' del nodo 'v')

**EJEMPLO DE USO DE GRAFOS (DFS):**
```
procedure DFS(G, v)
begin
    visitado[v] ← T
    for each u in G.adj[v] do
    begin
        if (visitado[u] = F) then
        begin
            call DFS(G, u)
        end
    end
end
```

**DESCRIPCIÓN DEL ALGORITMO A TRADUCIR:**
{descripcion}

**INSTRUCCIONES FINALES:**
1. Genera SOLO el bloque de pseudocódigo, sin explicaciones, títulos ni texto introductorio.
2. Usa EXACTAMENTE los símbolos y la sintaxis indicados.
3. Estructura correcta con `begin/end` para cada bloque de control.
4. Si el algoritmo es de grafos (BFS, DFS, Dijkstra, etc.), DEBES usar la sintaxis de `Graph G` y `G.adj[v]`.

**PSEUDOCÓDIGO:**
"""
        
        return self._llamar_llm(prompt, max_tokens=1500)
    
    def validar_analisis_complejidad(self, pseudocodigo: str, analisis: Dict) -> Dict:
        """
        Valida el análisis de complejidad usando el LLM        
        Args:
            pseudocodigo: El código analizado
            analisis: El resultado del análisis automático        
        Returns:
            Dict con validación concisa
        """

        modo = self.modo_conciso

        if modo:
            max_tokens = 500
            instruccion = "Se BREVE (máximo 2 líneas por campo de texto)"
        else:
            max_tokens = 2000
            instruccion = "Proporciona explicaciones detalladas"

        analisis_dict = analisis if isinstance(analisis, dict) else {}

        if not self.client:
            return {
                'validado': False,
                'mensaje': 'No hay conexión con LLM',
                'sugerencias': []
            }

        prompt = f"""
Eres un experto en el Análisis de Complejidad de Algoritmos. Tu tarea es analizar rigurosamente el siguiente pseudocódigo y devolver tu análisis de complejidad en formato JSON estrictamente.

**PSEUDOCÓDIGO:**
```
{pseudocodigo}
```

**ANÁLISIS AUTOMÁTICO:**
- Peor Caso: {analisis_dict.get('peor_caso', 'N/A')}
- Mejor Caso: {analisis_dict.get('mejor_caso', 'N/A')}
- Caso Promedio: {analisis_dict.get('caso_promedio', 'N/A')}

**INSTRUCCIONES:**
- Responde SOLO en formato JSON
- NO agregues explicaciones fuera del JSON
- Determina la complejidad del PEOR CASO (O), el MEJOR CASO (Ω) y el CASO PROMEDIO/COTA AJUSTADA (Θ).
- Sé BREVE y DIRECTO en las justificaciones
- Máximo 2 líneas por campo de texto

**FORMATO DE SALIDA EJEMPLO (Solo el JSON):**
{{
    "peor_caso_correcto": "O(n)",
    "mejor_caso_correcto": "Ω(1)",
    "caso_promedio_correcto": "Θ(n)",
    "justificacion_matematica": "El análisis automático parece correcto/incorrecto porque...",
    "correcto": true,
    "tecnica_analisis": "Conteo de Frecuencia"
}}

SOLO el JSON, sin texto adicional.
"""
    
        respuesta_limpia = ""
        response = None # Inicializamos para el manejo de excepciones
        
        if self.provider == "gemini":
            try:
                # El modelo está entrenado para seguir la instrucción del prompt (SOLO JSON)
                response = self.model.generate_content(prompt)
                
                # MANEJO DE ERRORES (Filtro de seguridad, finish_reason: 2)
                if not response.candidates or response.candidates[0].finish_reason.name != 'STOP':
                    finish_reason = response.candidates[0].finish_reason.name if response.candidates else "NO_CANDIDATE"
                    return {
                        'validado': False,
                        'mensaje': f'Respuesta bloqueada o fallida. Razón de finalización: {finish_reason} (Posiblemente filtro de seguridad).',
                        'respuesta_cruda': response.text if response.candidates else "No se pudo generar respuesta."
                    }
                
                respuesta_limpia = response.text.strip()
                
            except Exception as e:
                # Captura el error si la API falla completamente
                return {
                    'validado': False,
                    'error': f'Error en API de Gemini (fallo en la respuesta): {str(e)}',
                    'respuesta_cruda': 'La respuesta falló antes de ser capturada.' 
                }
        
        # === PARSEO JSON UNIFICADO ===
        try:
            # Elimina el markdown JSON si existe
            json_match = re.search(r'```json\s*(.*?)\s*```', respuesta_limpia, re.DOTALL)
            final_json_string = json_match.group(1) if json_match else respuesta_limpia.strip()
            
            validacion = json.loads(final_json_string)
            
            return {
                'validado': True,
                'correcto': validacion.get('correcto', False),
                'peor_caso_sugerido': validacion.get('peor_caso_correcto', ''),
                'mejor_caso_sugerido': validacion.get('mejor_caso_correcto', ''),
                'caso_promedio_sugerido': validacion.get('caso_promedio_correcto', ''),
                'justificacion': validacion.get('justificacion_matematica', 'N/A'), # <--- MAPEO CORRECTO
                'errores': validacion.get('errores_detectados', []), # <--- MAPEO CORRECTO
                'tecnica': validacion.get('tecnica_analisis', 'No especificada')
            }
        
        except json.JSONDecodeError:
            return {
                'validado': False, 
                'respuesta_cruda': respuesta_limpia,
                'mensaje': 'Respuesta recibida pero no en formato JSON válido. Revisa la consola para el contenido crudo.'
            }
        except Exception as e:
            # Captura errores genéricos durante el parseo
            return {
                'validado': False,
                'error': str(e),
                'respuesta_cruda': respuesta_limpia
            }
    
    def generar_explicacion_detallada(self, pseudocodigo: str, analisis: Dict) -> str:
        """
        Genera una explicación detallada y educativa del algoritmo
        
        Args:
            pseudocodigo: El código a explicar
            analisis: El análisis de complejidad
        
        Returns:
            Explicación en texto markdown
        """
        prompt = f"""
Eres un profesor experto en algoritmos. Genera una explicación educativa y detallada.

**PSEUDOCÓDIGO:**
```
{pseudocodigo}
```

**ANÁLISIS DE COMPLEJIDAD:**
- Peor Caso: {analisis.get('peor_caso', 'N/A')}
- Mejor Caso: {analisis.get('mejor_caso', 'N/A')}
- Caso Promedio: {analisis.get('caso_promedio', 'N/A')}

**GENERA UNA EXPLICACIÓN QUE INCLUYA:**

1. **¿Qué hace el algoritmo?**
   - Descripción clara en lenguaje simple
   - Propósito y casos de uso

2. **Análisis línea por línea:**
   - Explicación de cada estructura de control
   - Cuántas veces se ejecuta cada parte

3. **Justificación matemática de la complejidad:**
   - Ecuaciones de recurrencia (si aplica)
   - Sumatorias y su resolución
   - Aplicación de técnicas (Master Theorem, sustitución, etc.)

4. **Ejemplos concretos:**
   - Para n=10, n=100, n=1000
   - Número de operaciones estimadas

5. **Comparación:**
   - Con otros algoritmos similares
   - Cuándo usar este algoritmo

6. **Visualización conceptual:**
   - Descripción de cómo se vería un diagrama de ejecución

Usa lenguaje claro, formato markdown, y sé educativo.
"""
        
        return self._llamar_llm(prompt, max_tokens=3000)
    
    def generar_diagrama_seguimiento(self, pseudocodigo: str) -> str:
        """
        Genera un diagrama de flujo de un algoritmo en formato DOT de Graphviz.
        Fuerza la salida a un string JSON.
        Args:
            pseudocodigo: El algoritmo a diagramar.
            
        Returns:
            String JSON plano que contiene el código DOT de Graphviz.
        """
        prompt = f"""
Eres un motor de generación de diagramas de flujo. Analiza el siguiente pseudocódigo.
Debes generar estrictamente el código DOT de Graphviz para representar su diagrama de flujo.
Usa el formato DOT para Graphviz.
Asegúrate de que el diagrama sea completo, con nodos de inicio, fin, procesos, decisiones y manejo de ciclos/recursión.
Si el algoritmo es recursivo, representa el flujo con los bloques de caso base, caso recursivo y las llamadas.

**PSEUDOCÓDIGO:**
```
{pseudocodigo}
```

**INSTRUCCIONES:**
- Responde SOLO en formato JSON
- NO agregues explicaciones fuera del JSON

**FORMATO DE SALIDA EJEMPLO (Solo el JSON):**
{{
    "dot_code": "digraph {{ ... tu código DOT aquí ... }}",
    "is_recursive": true/false
}}

"""
        
        respuesta_limpia = ""
        response = None # Inicializamos para el manejo de excepciones
        
        if self.provider == "gemini":
            try:
                # El modelo está entrenado para seguir la instrucción del prompt (SOLO JSON)
                response = self.model.generate_content(prompt)
                
                # MANEJO DE ERRORES (Filtro de seguridad, finish_reason: 2)
                if not response.candidates or response.candidates[0].finish_reason.name != 'STOP':
                    finish_reason = response.candidates[0].finish_reason.name if response.candidates else "NO_CANDIDATE"
                    return {
                        'validado': False,
                        'mensaje': f'Respuesta bloqueada o fallida. Razón de finalización: {finish_reason} (Posiblemente filtro de seguridad).',
                        'respuesta_cruda': response.text if response.candidates else "No se pudo generar respuesta."
                    }
                
                respuesta_limpia = response.text.strip()
                
            except Exception as e:
                # Captura el error si la API falla completamente
                return {
                    'validado': False,
                    'error': f'Error en API de Gemini (fallo en la respuesta): {str(e)}',
                    'respuesta_cruda': 'La respuesta falló antes de ser capturada.' 
                }
        
        # === PARSEO JSON UNIFICADO ===
        try:
            # Elimina el markdown JSON si existe
            json_match = re.search(r'```json\s*(.*?)\s*```', respuesta_limpia, re.DOTALL)
            final_json_string = json_match.group(1) if json_match else respuesta_limpia.strip()
            
            validacion = json.loads(final_json_string)
            
            return {
                "dot_code": validacion.get("dot_code", ""),
                "is_recursive": validacion.get("is_recursive", False)
            }
        
        except json.JSONDecodeError:
            return {
                'validado': False, 
                'respuesta_cruda': respuesta_limpia,
                'mensaje': 'Respuesta recibida pero no en formato JSON válido. Revisa la consola para el contenido crudo.'
            }
        except Exception as e:
            # Captura errores genéricos durante el parseo
            return {
                'validado': False,
                'error': str(e),
                'respuesta_cruda': respuesta_limpia
            }


# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================

def configurar_api_key_interactivo(provider: str = "gemini"):
    """
    Función interactiva para configurar la API key
    """
    print(f"\n{'='*70}")
    print(f"  CONFIGURACIÓN DE API KEY PARA {provider.upper()}")
    print('='*70)
    
    instrucciones = {
        "gemini": {
            "url": "https://makersuite.google.com/app/apikey",
            "pasos": [
                "1. Ve a https://makersuite.google.com/app/apikey",
                "2. Inicia sesión con tu cuenta de Google",
                "3. Clic en 'Create API Key'",
                "4. Copia la key generada (empieza con 'AIza...')"
            ],
            "package": "google-generativeai"
        }
    }
    
    info = instrucciones.get(provider, instrucciones["gemini"])
    
    print("\n📋 PASOS PARA OBTENER API KEY:")
    for paso in info["pasos"]:
        print(f"   {paso}")
    
    print(f"\n🔗 URL: {info['url']}")
    print(f"\n📦 Instalar librería: pip install {info['package']}")
    
    print("\n" + "="*70)
    print("OPCIONES DE CONFIGURACIÓN:")
    print("="*70)
    print("  [1] Ingresar API key para esta sesión (temporal)")
    print("  [2] Mostrar cómo guardar permanentemente")
    print("  [3] Probar conexión con API key existente")
    print("  [0] Cancelar")
    
    opcion = input("\nSelecciona una opción: ").strip()
    
    if opcion == "1":
        api_key = input("\n🔑 Ingresa tu API key: ").strip()
        llm = LLMIntegration(provider=provider, api_key=api_key)
        
        if llm.client:
            print("\n✅ API key configurada temporalmente")
            print("ℹ️  Válida solo para esta sesión")
            return llm
        else:
            print("\n❌ Error al configurar API key")
            return None
    
    elif opcion == "2":
        var_name = {
            "gemini": "GEMINI_API_KEY",
        }.get(provider, "API_KEY")
        
        print(f"\n{'='*70}")
        print("CONFIGURACIÓN PERMANENTE")
        print('='*70)
        
        print("\n🪟 **Windows (CMD):**")
        print(f'   setx {var_name} "tu_api_key_aqui"')
        
        print("\n🪟 **Windows (PowerShell):**")
        print(f'   [Environment]::SetEnvironmentVariable("{var_name}", "tu_api_key", "User")')

        print("\n" + "="*70)
        input("Presiona ENTER para continuar...")
        return None
    
    elif opcion == "3":
        llm = LLMIntegration(provider=provider)
        if llm.client:
            print("\n✅ Conexión exitosa con API configurada")
            
            # Hacer prueba simple
            try:
                print("\n🧪 Haciendo prueba de conexión...")
                respuesta = llm._llamar_llm("Di 'Hola' si me recibes", max_tokens=10)
                print(f"📨 Respuesta: {respuesta[:50]}...")
                print("✅ Prueba exitosa")
                return llm
            except Exception as e:
                print(f"❌ Error en prueba: {e}")
                return None
        else:
            print(f"\n❌ No se encontró API key configurada")
            print(f"   Configure la variable: {llm._get_env_var_name()}")
            return None
    
    else:
        print("\n❌ Configuración cancelada")
        return None


# ============================================================================
# EJEMPLO DE USO Y PRUEBAS
# ============================================================================

if __name__ == "__main__":
    print("="*80)
    print(" "*25 + "MÓDULO DE INTEGRACIÓN CON LLMs")
    print("="*80)
    
    # Verificar API keys configuradas
    gemini_key = os.getenv("GEMINI_API_KEY")
    
    print("\n📊 ESTADO DE CONFIGURACIÓN:")
    print(f"  ├─ Gemini:  {'✅ Configurada' if gemini_key else '❌ No configurada'}")
    
    if not any([gemini_key]):
        print("\n⚠️  NO HAY API KEYS CONFIGURADAS")
        print("\n¿Deseas configurar una ahora?")
        print("  [1] Gemini (Recomendado - Gratis)")
        print("  [0] Salir")
        
        opcion = input("\nSelecciona: ").strip()
        
        providers = {"1": "gemini"}
        if opcion in providers:
            llm = configurar_api_key_interactivo(providers[opcion])
        else:
            print("\n👋 Saliendo...")
            exit(0)
    else:
        # Usar el primero disponible
        if gemini_key:
            provider = "gemini"
        
        llm = LLMIntegration(provider=provider)
    
    # Si hay LLM configurado, hacer prueba
    if llm and llm.client:
        print(f"\n{'='*80}")
        print("🧪 PRUEBA DE FUNCIONALIDADES")
        print('='*80)
        
        print("\n1️⃣  TRADUCCIÓN DE LENGUAJE NATURAL A PSEUDOCÓDIGO")
        print("-"*80)
        
        descripcion = "Algoritmo que encuentre el elemento máximo en un arreglo"
        print(f"Descripción: {descripcion}")
        print("\n⏳ Traduciendo...")
        
        pseudocodigo = llm.traducir_lenguaje_natural_a_pseudocodigo(descripcion)
        print("\n📝 Pseudocódigo generado:")
        print(pseudocodigo)
        
        input("\n\nPresiona ENTER para continuar con más pruebas...")
        
        # Más pruebas si se desea...