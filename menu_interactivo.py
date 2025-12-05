"""
Menú Interactivo del Analizador de Complejidades
Interfaz principal para usar todas las funcionalidades del sistema
"""

import os
import sys
from typing import Optional

# Importar módulos del proyecto
try:
    from main import analizar_algoritmo, Parser, ComplexityAnalyzer, ReportGenerator
    from diagram_generator import DiagramGenerator
    from llm_integration import LLMIntegration, configurar_api_key
    from test_suite import crear_suite_pruebas
except ImportError as e:
    print(f"Error: No se pudieron importar los módulos necesarios")
    print(f"Asegúrate de que todos los archivos estén en el mismo directorio")
    print(f"Detalles: {e}")
    sys.exit(1)


class MenuInteractivo:
    """Clase principal del menú interactivo"""
    
    def __init__(self):
        self.pseudocodigo_actual = ""
        self.analisis_actual = None
        self.llm = None
        self.clear_command = 'cls' if os.name == 'nt' else 'clear'
    
    def limpiar_pantalla(self):
        """Limpia la pantalla de la consola"""
        os.system(self.clear_command)
    
    def mostrar_header(self):
        """Muestra el encabezado del programa"""
        print("╔" + "═" * 78 + "╗")
        print("║" + " " * 78 + "║")
        print("║" + "      ANALIZADOR DE COMPLEJIDADES DE ALGORITMOS".center(78) + "║")
        print("║" + "      Análisis y Diseño de Algoritmos - Proyecto Final".center(78) + "║")
        print("║" + " " * 78 + "║")
        print("╚" + "═" * 78 + "╝")
        print()
    
    def mostrar_menu_principal(self):
        """Muestra el menú principal"""
        print("\n" + "─" * 80)
        print("MENÚ PRINCIPAL".center(80))
        print("─" * 80)
        print()
        print("  1. Ingresar pseudocódigo manualmente")
        print("  2. Cargar pseudocódigo desde archivo")
        print("  3. Traducir lenguaje natural a pseudocódigo (requiere LLM)")
        print("  4. Usar ejemplo predefinido")
        print()
        print("  5. Analizar pseudocódigo actual")
        print("  6. Ver análisis detallado")
        print("  7. Generar diagramas y visualizaciones")
        print("  8. Validar con LLM (requiere API)")
        print()
        print("  9. Ejecutar suite de pruebas completa")
        print(" 10. Exportar resultados a archivo")
        print()
        print(" 11. Configurar integración con LLM")
        print(" 12. Acerca del proyecto")
        print()
        print("  0. Salir")
        print()
        print("─" * 80)
    
    def ingresar_pseudocodigo_manual(self):
        """Permite ingresar pseudocódigo línea por línea"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("INGRESO DE PSEUDOCÓDIGO")
        print("─" * 80)
        print("Ingresa tu pseudocódigo línea por línea.")
        print("Escribe 'FIN' en una línea sola para terminar.")
        print("─" * 80)
        print()
        
        lineas = []
        print("Ejemplo de formato:")
        print("  begin")
        print("      for i ← 1 to n do")
        print("      begin")
        print("          suma ← suma + 1")
        print("      end")
        print("  end")
        print()
        print("Comienza a escribir:")
        print()
        
        while True:
            linea = input(">>> ")
            if linea.strip().upper() == 'FIN':
                break
            lineas.append(linea)
        
        self.pseudocodigo_actual = "\n".join(lineas)
        print("\n✓ Pseudocódigo capturado correctamente")
        input("\nPresiona ENTER para continuar...")
    
    def cargar_desde_archivo(self):
        """Carga pseudocódigo desde un archivo"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("CARGAR DESDE ARCHIVO")
        print("─" * 80)
        
        nombre_archivo = input("Ingresa el nombre del archivo (con extensión): ").strip()
        
        try:
            with open(nombre_archivo, 'r', encoding='utf-8') as f:
                self.pseudocodigo_actual = f.read()
            print(f"\n✓ Archivo '{nombre_archivo}' cargado correctamente")
            print(f"\nContenido:")
            print("─" * 80)
            print(self.pseudocodigo_actual)
            print("─" * 80)
        except FileNotFoundError:
            print(f"\n✗ Error: El archivo '{nombre_archivo}' no existe")
        except Exception as e:
            print(f"\n✗ Error al cargar el archivo: {e}")
        
        input("\nPresiona ENTER para continuar...")
    
    def traducir_lenguaje_natural(self):
        """Traduce descripción en lenguaje natural a pseudocódigo"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("TRADUCCIÓN DE LENGUAJE NATURAL")
        print("─" * 80)
        
        if not self.llm:
            print("⚠ No hay integración con LLM configurada")
            respuesta = input("\n¿Deseas configurar ahora? (s/n): ").strip().lower()
            if respuesta == 's':
                self.configurar_llm()
                if not self.llm:
                    input("\nPresiona ENTER para continuar...")
                    return
            else:
                input("\nPresiona ENTER para continuar...")
                return
        
        print("\nDescribe el algoritmo que deseas crear:")
        print("(Puedes escribir varias líneas, termina con 'FIN')")
        print()
        
        lineas_descripcion = []
        while True:
            linea = input(">>> ")
            if linea.strip().upper() == 'FIN':
                break
            lineas_descripcion.append(linea)
        
        descripcion = "\n".join(lineas_descripcion)
        
        print("\n🤖 Traduciendo con LLM...")
        pseudocodigo = self.llm.traducir_lenguaje_natural_a_pseudocodigo(descripcion)
        
        print("\n✓ Pseudocódigo generado:")
        print("─" * 80)
        print(pseudocodigo)
        print("─" * 80)
        
        respuesta = input("\n¿Deseas usar este pseudocódigo? (s/n): ").strip().lower()
        if respuesta == 's':
            self.pseudocodigo_actual = pseudocodigo
            print("✓ Pseudocódigo guardado")
        
        input("\nPresiona ENTER para continuar...")
    
    def usar_ejemplo_predefinido(self):
        """Muestra ejemplos predefinidos para seleccionar"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("EJEMPLOS PREDEFINIDOS")
        print("─" * 80)
        
        ejemplos = {
            '1': ('Constante', """begin
    x ← 10
    y ← 20
    z ← x + y
end"""),
            '2': ('Lineal', """begin
    suma ← 0
    for i ← 1 to n do
    begin
        suma ← suma + 1
    end
end"""),
            '3': ('Cuadrático', """begin
    for i ← 1 to n do
    begin
        for j ← 1 to n do
        begin
            matriz[i][j] ← i * j
        end
    end
end"""),
            '4': ('Logarítmico', """begin
    i ← 1
    while (i < n) do
    begin
        x ← x + 1
        i ← i * 2
    end
end"""),
            '5': ('Búsqueda Binaria', """begin
    izq ← 1
    der ← n
    while (izq <= der) do
    begin
        medio ← (izq + der) / 2
        if (A[medio] = valor) then
        begin
            resultado ← medio
        end
        if (A[medio] < valor) then
        begin
            izq ← medio + 1
        end
        else
        begin
            der ← medio - 1
        end
    end
end"""),
            '6': ('Bubble Sort', """begin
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
end""")
        }
        
        print("\nEjemplos disponibles:")
        for key, (nombre, _) in ejemplos.items():
            print(f"  {key}. {nombre}")
        print("  0. Volver")
        print()
        
        opcion = input("Selecciona un ejemplo: ").strip()
        
        if opcion in ejemplos:
            nombre, codigo = ejemplos[opcion]
            print(f"\n✓ Ejemplo seleccionado: {nombre}")
            print("─" * 80)
            print(codigo)
            print("─" * 80)
            self.pseudocodigo_actual = codigo
        elif opcion != '0':
            print("\n✗ Opción inválida")
        
        input("\nPresiona ENTER para continuar...")
    
    def analizar_pseudocodigo(self):
        """Analiza el pseudocódigo actual"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("ANÁLISIS DE COMPLEJIDAD")
        print("─" * 80)
        
        if not self.pseudocodigo_actual:
            print("\n✗ No hay pseudocódigo para analizar")
            print("   Por favor, ingresa un pseudocódigo primero (opción 1, 2, 3 o 4)")
            input("\nPresiona ENTER para continuar...")
            return
        
        print("\nPseudocódigo a analizar:")
        print("─" * 80)
        print(self.pseudocodigo_actual)
        print("─" * 80)
        print("\n🔄 Analizando...")
        
        try:
            self.analisis_actual = analizar_algoritmo(self.pseudocodigo_actual, mostrar_reporte=False)
            
            if self.analisis_actual:
                print("\n✓ Análisis completado\n")
                print("═" * 80)
                print("RESULTADOS:")
                print("═" * 80)
                print(f"  Peor Caso:     {self.analisis_actual['peor_caso']}")
                print(f"  Mejor Caso:    {self.analisis_actual['mejor_caso']}")
                print(f"  Caso Promedio: {self.analisis_actual['caso_promedio']}")
                print("═" * 80)
            else:
                print("\n✗ Error en el análisis")
        
        except Exception as e:
            print(f"\n✗ Error: {e}")
            import traceback
            traceback.print_exc()
        
        input("\nPresiona ENTER para continuar...")
    
    def ver_analisis_detallado(self):
        """Muestra el análisis detallado paso a paso"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("ANÁLISIS DETALLADO")
        print("─" * 80)
        
        if not self.analisis_actual:
            print("\n✗ No hay análisis disponible")
            print("   Por favor, analiza un pseudocódigo primero (opción 5)")
            input("\nPresiona ENTER para continuar...")
            return
        
        reporte = ReportGenerator.generate_console_report(
            self.analisis_actual, 
            self.pseudocodigo_actual
        )
        print(reporte)
        
        input("\nPresiona ENTER para continuar...")
    
    def generar_diagramas(self):
        """Genera diagramas y visualizaciones"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("DIAGRAMAS Y VISUALIZACIONES")
        print("─" * 80)
        
        if not self.analisis_actual:
            print("\n✗ No hay análisis disponible")
            print("   Por favor, analiza un pseudocódigo primero (opción 5)")
            input("\nPresiona ENTER para continuar...")
            return
        
        try:
            parser = Parser(self.pseudocodigo_actual)
            ast = parser.parse()
            
            diagrams = DiagramGenerator()
            
            print("\nGenerando diagramas...")
            print("\n1. DIAGRAMA DE FLUJO:")
            print(diagrams.generar_diagrama_flujo(ast))
            
            print("\n\n2. ÁRBOL DE EJECUCIÓN:")
            print(diagrams.generar_arbol_ejecucion(ast, self.analisis_actual['pasos']))
            
            print("\n\n3. RESUMEN VISUAL:")
            print(diagrams.generar_resumen_visual(self.analisis_actual, self.pseudocodigo_actual))
            
        except Exception as e:
            print(f"\n✗ Error al generar diagramas: {e}")
        
        input("\nPresiona ENTER para continuar...")
    
    def validar_con_llm(self):
        """Valida el análisis usando un LLM"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("VALIDACIÓN CON LLM")
        print("─" * 80)
        
        if not self.analisis_actual:
            print("\n✗ No hay análisis disponible")
            input("\nPresiona ENTER para continuar...")
            return
        
        if not self.llm:
            print("⚠ No hay integración con LLM configurada")
            respuesta = input("\n¿Deseas configurar ahora? (s/n): ").strip().lower()
            if respuesta == 's':
                self.configurar_llm()
                if not self.llm:
                    input("\nPresiona ENTER para continuar...")
                    return
            else:
                input("\nPresiona ENTER para continuar...")
                return
        
        print("\n🤖 Validando análisis con LLM...")
        validacion = self.llm.validar_analisis_complejidad(
            self.pseudocodigo_actual,
            self.analisis_actual
        )
        
        print("\n" + "═" * 80)
        print("RESULTADO DE LA VALIDACIÓN:")
        print("═" * 80)
        
        if validacion.get('validado'):
            if validacion.get('correcto'):
                print("✓ El análisis es CORRECTO")
            else:
                print("✗ El análisis tiene ERRORES")
                if 'errores' in validacion:
                    print("\nErrores encontrados:")
                    for error in validacion['errores']:
                        print(f"  - {error}")
            
            if 'complejidad_sugerida' in validacion:
                print(f"\nComplejidad sugerida: {validacion['complejidad_sugerida']}")
            
            if 'explicacion' in validacion:
                print(f"\nExplicación:")
                print(validacion['explicacion'])
        else:
            print("⚠ No se pudo validar el análisis")
            if 'error' in validacion:
                print(f"Error: {validacion['error']}")
        
        input("\nPresiona ENTER para continuar...")
    
    def ejecutar_suite_pruebas(self):
        """Ejecuta la suite completa de pruebas"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("SUITE DE PRUEBAS COMPLETA")
        print("─" * 80)
        print("\nEjecutando todas las pruebas del sistema...")
        print("Esto puede tardar varios segundos...\n")
        
        input("Presiona ENTER para iniciar...")
        
        suite = crear_suite_pruebas()
        resultados = suite.ejecutar_todas(exportar=False)
        
        input("\nPresiona ENTER para continuar...")
    
    def exportar_resultados(self):
        """Exporta los resultados a un archivo"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("EXPORTAR RESULTADOS")
        print("─" * 80)
        
        if not self.analisis_actual:
            print("\n✗ No hay análisis para exportar")
            input("\nPresiona ENTER para continuar...")
            return
        
        nombre_archivo = input("\nNombre del archivo (sin extensión): ").strip()
        if not nombre_archivo:
            nombre_archivo = "analisis_resultado"
        
        nombre_completo = f"{nombre_archivo}.txt"
        
        try:
            ReportGenerator.export_to_file(
                self.analisis_actual,
                self.pseudocodigo_actual,
                nombre_completo
            )
            print(f"\n✓ Resultados exportados a: {nombre_completo}")
        except Exception as e:
            print(f"\n✗ Error al exportar: {e}")
        
        input("\nPresiona ENTER para continuar...")
    
    def configurar_llm(self):
        """Configura la integración con LLM"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("CONFIGURACIÓN DE LLM")
        print("─" * 80)
        
        print("\nProveedores disponibles:")
        print("  1. Claude (Anthropic)")
        print("  2. ChatGPT (OpenAI)")
        print("  0. Cancelar")
        
        opcion = input("\nSelecciona un proveedor: ").strip()
        
        if opcion == '1':
            self.llm = configurar_api_key("claude")
        elif opcion == '2':
            self.llm = configurar_api_key("openai")
        
        input("\nPresiona ENTER para continuar...")
    
    def acerca_del_proyecto(self):
        """Muestra información del proyecto"""
        self.limpiar_pantalla()
        self.mostrar_header()
        print("ACERCA DEL PROYECTO")
        print("─" * 80)
        print("""
Este sistema fue desarrollado como proyecto final para el curso de
Análisis y Diseño de Algoritmos.

FUNCIONALIDADES:
  • Análisis automático de complejidad computacional
  • Notaciones O, Ω y Θ
  • Generación de diagramas y visualizaciones
  • Integración con LLMs (Claude, ChatGPT)
  • Suite completa de pruebas
  • Exportación de resultados

TECNOLOGÍAS:
  • Python 3.7+
  • Parsing y análisis sintáctico
  • APIs de modelos de lenguaje
  • Generación de reportes

ESTRUCTURAS SOPORTADAS:
  • Ciclos: for, while, repeat-until
  • Condicionales: if-then-else
  • Asignaciones y expresiones
  • Arreglos y estructuras de datos
  • Llamadas a procedimientos

Para más información, consulta la documentación del proyecto.
        """)
        print("─" * 80)
        input("\nPresiona ENTER para continuar...")
    
    def ejecutar(self):
        """Ejecuta el menú principal"""
        while True:
            self.limpiar_pantalla()
            self.mostrar_header()
            
            # Mostrar estado actual
            if self.pseudocodigo_actual:
                print("Estado: ✓ Pseudocódigo cargado", end="")
                if self.analisis_actual:
                    print(" | ✓ Análisis realizado", end="")
                print()
            else:
                print("Estado: ⚠ Sin pseudocódigo")
            
            self.mostrar_menu_principal()
            
            opcion = input("Selecciona una opción: ").strip()
            
            if opcion == '1':
                self.ingresar_pseudocodigo_manual()
            elif opcion == '2':
                self.cargar_desde_archivo()
            elif opcion == '3':
                self.traducir_lenguaje_natural()
            elif opcion == '4':
                self.usar_ejemplo_predefinido()
            elif opcion == '5':
                self.analizar_pseudocodigo()
            elif opcion == '6':
                self.ver_analisis_detallado()
            elif opcion == '7':
                self.generar_diagramas()
            elif opcion == '8':
                self.validar_con_llm()
            elif opcion == '9':
                self.ejecutar_suite_pruebas()
            elif opcion == '10':
                self.exportar_resultados()
            elif opcion == '11':
                self.configurar_llm()
            elif opcion == '12':
                self.acerca_del_proyecto()
            elif opcion == '0':
                self.limpiar_pantalla()
                print("\n¡Gracias por usar el Analizador de Complejidades!")
                print("Hasta pronto.\n")
                break
            else:
                print("\n✗ Opción inválida")
                input("\nPresiona ENTER para continuar...")


# ============================================================================
# PUNTO DE ENTRADA PRINCIPAL
# ============================================================================

if __name__ == "__main__":
    menu = MenuInteractivo()
    menu.ejecutar()