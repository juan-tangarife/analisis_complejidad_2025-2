"""
Script de pruebas para el módulo LLM
"""

import os
from llm_integration import LLMIntegration, configurar_api_key_interactivo


def verificar_configuracion():
    """Verifica si hay API keys configuradas"""
    print("="*80)
    print(" "*30 + "VERIFICACIÓN DE API KEYS")
    print("="*80)
    
    gemini_key = os.getenv("GEMINI_API_KEY")
    
    print("\n📊 Estado:")
    print(f"  ├─ Gemini:  {'✅ ' + gemini_key[:20] + '...' if gemini_key else '❌ No configurada'}")
    
    return gemini_key


def prueba_conexion_basica(llm):
    """Prueba básica de conexión"""
    print("\n" + "="*80)
    print("🧪 PRUEBA 1: Conexión Básica")
    print("="*80)
    
    try:
        respuesta = llm._llamar_llm("Di 'Hola, conexión exitosa' si me recibes correctamente.", max_tokens=50)
        print("\n✅ Conexión exitosa!")
        print(f"📨 Respuesta del LLM:\n{respuesta}")
        return True
    except Exception as e:
        print(f"\n❌ Error en la conexión: {e}")
        return False


def prueba_traduccion(llm):
    """Prueba de traducción de lenguaje natural a pseudocódigo"""
    print("\n" + "="*80)
    print("🧪 PRUEBA 2: Traducción de Lenguaje Natural a Pseudocódigo")
    print("="*80)
    
    descripciones = [
        "Algoritmo que sume todos los números de 1 hasta n",
        "Buscar un elemento en un arreglo ordenado usando búsqueda binaria",
        "Ordenar un arreglo usando el método de burbuja"
    ]
    
    for i, desc in enumerate(descripciones, 1):
        print(f"\n📝 Descripción {i}:")
        print(f"   {desc}")
        print("\n⏳ Traduciendo...")
        
        try:
            pseudocodigo = llm.traducir_lenguaje_natural_a_pseudocodigo(desc)
            print("\n✅ Pseudocódigo generado:")
            print("-"*80)
            print(pseudocodigo)
            print("-"*80)
        except Exception as e:
            print(f"\n❌ Error: {e}")
        
        if i < len(descripciones):
            input("\nPresiona ENTER para continuar con la siguiente...")


def prueba_validacion(llm):
    """Prueba de validación de análisis"""
    print("\n" + "="*80)
    print("🧪 PRUEBA 3: Validación de Análisis de Complejidad")
    print("="*80)
    
    pseudocodigo = """begin
    for i ← 1 to n do
    begin
        for j ← 1 to n do
        begin
            suma ← suma + 1
        end
    end
end"""
    
    analisis = {
        'peor_caso': 'O(n²)',
        'mejor_caso': 'Ω(n²)',
        'caso_promedio': 'Θ(n²)'
    }
    
    print("\n📄 Pseudocódigo:")
    print(pseudocodigo)
    print("\n📊 Análisis a validar:")
    print(f"  Peor Caso: {analisis['peor_caso']}")
    print(f"  Mejor Caso: {analisis['mejor_caso']}")
    print(f"  Caso Promedio: {analisis['caso_promedio']}")
    
    print("\n⏳ Validando con el LLM...")
    
    try:
        validacion = llm.validar_analisis_complejidad(pseudocodigo, analisis)
        
        print("\n✅ Validación recibida:")
        print("-"*80)
        
        if validacion.get('validado'):
            if validacion.get('correcto'):
                print("✅ El análisis es CORRECTO")
            else:
                print("⚠️  El análisis tiene ERRORES")
            
            if 'justificacion' in validacion:
                print(f"\n📐 Justificación matemática:")
                print(validacion['justificacion'])
            
            if 'errores' in validacion and validacion['errores']:
                print(f"\n❌ Errores detectados:")
                for error in validacion['errores']:
                    print(f"   • {error}")
            
            if 'tecnica' in validacion:
                print(f"\n🔬 Técnica de análisis: {validacion['tecnica']}")
        else:
            print("❌ Error en la validación")
            if 'respuesta_cruda' in validacion:
                print("\n📄 Respuesta cruda del LLM:")
                print(validacion['respuesta_cruda'][:500] + "...")
        
        print("-"*80)
    except Exception as e:
        print(f"\n❌ Error: {e}")


def prueba_explicacion_detallada(llm):
    """Prueba de generación de explicaciones"""
    print("\n" + "="*80)
    print("🧪 PRUEBA 4: Explicación Detallada del Algoritmo")
    print("="*80)
    
    pseudocodigo = """begin
    i ← 1
    while (i < n) do
    begin
        x ← x + 1
        i ← i * 2
    end
end"""
    
    analisis = {
        'peor_caso': 'O(log n)',
        'mejor_caso': 'Ω(log n)',
        'caso_promedio': 'Θ(log n)'
    }
    
    print("\n📄 Pseudocódigo:")
    print(pseudocodigo)
    
    print("\n⏳ Generando explicación detallada...")
    
    try:
        explicacion = llm.generar_explicacion_detallada(pseudocodigo, analisis)
        
        print("\n✅ Explicación generada:")
        print("="*80)
        print(explicacion)
        print("="*80)
    except Exception as e:
        print(f"\n❌ Error: {e}")

def prueba_generacion_diagrama(llm):
    """Prueba de generación de diagrama AST/flujo (Graphviz)"""
    print("\n" + "="*80)
    print("🧪 PRUEBA 5: Generación de Diagrama AST/Flujo (Graphviz)")
    print("="*80)
    
    pseudocodigo = """begin
    for i ← 1 to n do
    begin
        if (i mod 2 = 0) then
            suma_even ← suma_even + i
        else
            suma_odd ← suma_odd + i
    end
end"""

    print("\n📄 Pseudocódigo:")
    print(pseudocodigo)
    
    print("\n⏳ Generando explicación detallada...")
    
    try:
        explicacion = llm.generar_diagrama_seguimiento(pseudocodigo)
        
        print("\n✅ Explicación generada:")
        print("="*80)
        print(explicacion)
        print("="*80)
    except Exception as e:
        print(f"\n❌ Error: {e}")


def menu_principal():
    """Menú interactivo de pruebas"""
    print("\n" + "="*80)
    print(" "*25 + "🤖 MENÚ DE PRUEBAS LLM")
    print("="*80)
    print("\n  [1] Verificar configuración de API Keys")
    print("  [2] Configurar archivo .env")
    print("  [3] Prueba de conexión básica")
    print("  [4] Prueba de traducción (lenguaje natural → pseudocódigo)")
    print("  [5] Prueba de validación de análisis")
    print("  [6] Prueba de explicación detallada")
    print("  [7] Prueba de generación de diagrama AST/flujo (Graphviz) (pendiente)")
    print("  [8] Ejecutar TODAS las pruebas")
    print("  [0] Salir")
    
    return input("\n👉 Selecciona una opción: ").strip()


def main():
    """Función principal"""
    print("\n" + "🌟"*40)
    print(" "*20 + "SISTEMA DE PRUEBAS - MÓDULO LLM")
    print("🌟"*40)
    
    # Verificar configuración inicial
    gemini_key = verificar_configuracion()
    
    llm = None
    
    while True:
        opcion = menu_principal()
        
        if opcion == "0":
            print("\n👋 ¡Hasta luego!")
            break
        
        elif opcion == "1":
            verificar_configuracion()
        
        elif opcion == "2":
            from env_manager import configurar_env_interactivo
            configurar_env_interactivo()
            
            # Recargar para usar las nuevas keys
            from dotenv import load_dotenv
            load_dotenv('env.env', override=True)  # override=True recarga las variables
            
            # Reinicializar LLM con las nuevas keys
            llm = LLMIntegration("gemini")
        
        elif opcion in ["3", "4", "5", "6", "7", "8"]:
            # Necesitamos un LLM configurado
            if not llm or not llm.client:
                print("\n⚠️  Primero necesitas configurar una API Key")
                print("   Usa la opción [2] del menú")
                
                respuesta = input("\n¿Quieres configurar ahora? (s/n): ").strip().lower()
                if respuesta == 's':
                    llm = configurar_api_key_interactivo("gemini")
                    if not llm or not llm.client:
                        print("\n❌ No se pudo configurar. Regresando al menú...")
                        continue
                else:
                    continue
            
            # Ejecutar pruebas
            if opcion == "3":
                prueba_conexion_basica(llm)
            elif opcion == "4":
                prueba_traduccion(llm)
            elif opcion == "5":
                prueba_validacion(llm)
            elif opcion == "6":
                prueba_explicacion_detallada(llm)
            elif opcion == "7":
                prueba_generacion_diagrama(llm)
            elif opcion == "8":
                print("\n🚀 Ejecutando TODAS las pruebas...")
                prueba_conexion_basica(llm)
                input("\nPresiona ENTER para continuar...")
                prueba_traduccion(llm)
                input("\nPresiona ENTER para continuar...")
                prueba_validacion(llm)
                input("\nPresiona ENTER para continuar...")
                prueba_explicacion_detallada(llm)
                print("\n✅ Todas las pruebas completadas!")
        
        else:
            print("\n❌ Opción no válida")
        
        input("\n\nPresiona ENTER para volver al menú...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Programa interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()