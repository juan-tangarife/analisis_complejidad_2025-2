"""
Suite de Pruebas Completa para el Analizador de Complejidades
Incluye más de 10 casos de prueba con diferentes estructuras algorítmicas
"""

from main import analizar_algoritmo, ReportGenerator


class TestSuite:
    """Clase para ejecutar y validar pruebas"""
    
    def __init__(self):
        self.tests = []
        self.resultados = []
    
    def agregar_prueba(self, nombre: str, pseudocodigo: str, 
                       complejidad_esperada: str, descripcion: str = ""):
        """Agrega una prueba al suite"""
        self.tests.append({
            'nombre': nombre,
            'pseudocodigo': pseudocodigo,
            'esperado': complejidad_esperada,
            'descripcion': descripcion
        })
    
    def ejecutar_todas(self, exportar: bool = False):
        """Ejecuta todas las pruebas registradas"""
        print("="*80)
        print("EJECUTANDO SUITE DE PRUEBAS COMPLETA")
        print("="*80)
        print(f"Total de pruebas: {len(self.tests)}\n")
        
        aprobadas = 0
        
        for i, test in enumerate(self.tests, 1):
            print(f"\n{'='*80}")
            print(f"PRUEBA {i}/{len(self.tests)}: {test['nombre']}")
            print(f"{'='*80}")
            
            if test['descripcion']:
                print(f"Descripción: {test['descripcion']}")
                print()
            
            resultado = analizar_algoritmo(test['pseudocodigo'], mostrar_reporte=True)
            
            if resultado:
                peor_caso = resultado['peor_caso']
                if test['esperado'] in peor_caso:
                    print(f"\n✓ PRUEBA APROBADA - Complejidad: {peor_caso}")
                    aprobadas += 1
                    estado = "APROBADA"
                else:
                    print(f"\n✗ PRUEBA FALLIDA")
                    print(f"  Esperado: {test['esperado']}")
                    print(f"  Obtenido: {peor_caso}")
                    estado = "FALLIDA"
                
                self.resultados.append({
                    'nombre': test['nombre'],
                    'estado': estado,
                    'esperado': test['esperado'],
                    'obtenido': peor_caso
                })
                
                # Exportar si se solicita
                if exportar:
                    filename = f"test_{i}_{test['nombre'].replace(' ', '_')}.txt"
                    ReportGenerator.export_to_file(
                        resultado, 
                        test['pseudocodigo'], 
                        filename
                    )
            else:
                print("\n✗ ERROR EN LA PRUEBA")
                self.resultados.append({
                    'nombre': test['nombre'],
                    'estado': 'ERROR',
                    'esperado': test['esperado'],
                    'obtenido': 'Error'
                })
        
        # Resumen final
        print("\n" + "="*80)
        print("RESUMEN DE PRUEBAS")
        print("="*80)
        print(f"Total de pruebas: {len(self.tests)}")
        print(f"Aprobadas: {aprobadas}")
        print(f"Fallidas: {len(self.tests) - aprobadas}")
        print(f"Tasa de éxito: {(aprobadas/len(self.tests)*100):.1f}%")
        print("="*80)
        
        return self.resultados


# ============================================================================
# DEFINICIÓN DE CASOS DE PRUEBA
# ============================================================================

def crear_suite_pruebas():
    """Crea y retorna una suite con todos los casos de prueba"""
    suite = TestSuite()
    
    # PRUEBA 1: Constante
    suite.agregar_prueba(
        nombre="Algoritmo_Constante",
        pseudocodigo="""
begin
    x ← 10
    y ← 20
    z ← x + y
    resultado ← z * 2
end
""",
        complejidad_esperada="O(1)",
        descripcion="Algoritmo con solo operaciones de asignación"
    )
    
    # PRUEBA 2: Lineal simple
    suite.agregar_prueba(
        nombre="Lineal_Simple",
        pseudocodigo="""
begin
    suma ← 0
    for i ← 1 to n do
    begin
        suma ← suma + i
    end
end
""",
        complejidad_esperada="O(n)",
        descripcion="Un solo ciclo que itera n veces"
    )
    
    # PRUEBA 3: Cuadrático
    suite.agregar_prueba(
        nombre="Cuadratico_Ciclos_Anidados",
        pseudocodigo="""
begin
    for i ← 1 to n do
    begin
        for j ← 1 to n do
        begin
            matriz[i][j] ← i * j
        end
    end
end
""",
        complejidad_esperada="O(n^2)",
        descripcion="Dos ciclos anidados, clásico O(n²)"
    )
    
    # PRUEBA 4: Logarítmico
    suite.agregar_prueba(
        nombre="Logaritmico_Busqueda_Binaria",
        pseudocodigo="""
begin
    izq ← 1
    der ← n
    while (izq < der) do
    begin
        medio ← (izq + der) / 2
        if (A[medio] = valor) then
        begin
            resultado ← medio
        end
        izq ← medio + 1
        der ← der / 2
    end
end
""",
        complejidad_esperada="O(log(n))",
        descripcion="Patrón de búsqueda binaria"
    )
    
    # PRUEBA 5: N log N
    suite.agregar_prueba(
        nombre="N_Log_N_Ordenamiento",
        pseudocodigo="""
begin
    for i ← 1 to n do
    begin
        j ← i
        while (j > 1) do
        begin
            A[j] ← A[j] + 1
            j ← j / 2
        end
    end
end
""",
        complejidad_esperada="O(n·log(n))",
        descripcion="Ciclo lineal con operación logarítmica interna"
    )
    
    # PRUEBA 6: Cúbico
    suite.agregar_prueba(
        nombre="Cubico_Triple_Anidamiento",
        pseudocodigo="""
begin
    for i ← 1 to n do
    begin
        for j ← 1 to n do
        begin
            for k ← 1 to n do
            begin
                cubo[i][j][k] ← i + j + k
            end
        end
    end
end
""",
        complejidad_esperada="O(n^3)",
        descripcion="Tres ciclos anidados"
    )
    
    # PRUEBA 7: Condicional con diferentes casos
    suite.agregar_prueba(
        nombre="Condicional_Peor_Mejor_Caso",
        pseudocodigo="""
begin
    if (caso_favorable) then
    begin
        x ← 1
    end
    else
    begin
        for i ← 1 to n do
        begin
            suma ← suma + i
        end
    end
end
""",
        complejidad_esperada="O(n)",
        descripcion="Condicional donde el peor caso es O(n) y mejor caso O(1)"
    )
    
    # PRUEBA 8: REPEAT-UNTIL
    suite.agregar_prueba(
        nombre="Repeat_Until_Logaritmico",
        pseudocodigo="""
begin
    i ← 1
    repeat
        procesamiento ← A[i]
        i ← i * 2
    until (i >= n)
end
""",
        complejidad_esperada="O(log(n))",
        descripcion="Ciclo REPEAT con patrón multiplicativo"
    )
    
    # PRUEBA 9: Búsqueda lineal con salida temprana
    suite.agregar_prueba(
        nombre="Busqueda_Lineal",
        pseudocodigo="""
begin
    encontrado ← F
    i ← 1
    while (i <= length(A)) do
    begin
        if (A[i] = x) then
        begin
            encontrado ← T
            resultado ← i
        end
        i ← i + 1
    end
end
""",
        complejidad_esperada="O(n)",
        descripcion="Búsqueda lineal en arreglo"
    )
    
    # PRUEBA 10: Ciclos secuenciales
    suite.agregar_prueba(
        nombre="Ciclos_Secuenciales",
        pseudocodigo="""
begin
    for i ← 1 to n do
    begin
        A[i] ← i
    end
    for j ← 1 to n do
    begin
        B[j] ← j * 2
    end
    for k ← 1 to n do
    begin
        C[k] ← k * 3
    end
end
""",
        complejidad_esperada="O(n)",
        descripcion="Tres ciclos consecutivos (no anidados)"
    )
    
    # PRUEBA 11: Bubble Sort
    suite.agregar_prueba(
        nombre="Bubble_Sort",
        pseudocodigo="""
begin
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
end
""",
        complejidad_esperada="O(n^2)",
        descripcion="Implementación del algoritmo Bubble Sort"
    )
    
    # PRUEBA 12: Condicionales anidados complejos
    suite.agregar_prueba(
        nombre="Condicionales_Anidados",
        pseudocodigo="""
begin
    if (x > 0) then
    begin
        if (y > 0) then
        begin
            for i ← 1 to n do
            begin
                for j ← 1 to n do
                begin
                    matriz[i][j] ← 1
                end
            end
        end
        else
        begin
            for k ← 1 to n do
            begin
                vector[k] ← k
            end
        end
    end
    else
    begin
        z ← 5
    end
end
""",
        complejidad_esperada="O(n^2)",
        descripcion="Condicionales anidados con diferentes complejidades"
    )
    
    # PRUEBA 13: Suma de matriz triangular
    suite.agregar_prueba(
        nombre="Suma_Matriz_Triangular",
        pseudocodigo="""
begin
    suma ← 0
    for i ← 1 to n do
    begin
        for j ← 1 to i do
        begin
            suma ← suma + matriz[i][j]
        end
    end
end
""",
        complejidad_esperada="O(n^2)",
        descripcion="Suma de elementos de matriz triangular (ciclo interno depende de i)"
    )
    
    # PRUEBA 14: Potenciación rápida
    suite.agregar_prueba(
        nombre="Potenciacion_Rapida",
        pseudocodigo="""
begin
    resultado ← 1
    while (exponente > 0) do
    begin
        if (exponente mod 2 = 1) then
        begin
            resultado ← resultado * base
        end
        base ← base * base
        exponente ← exponente / 2
    end
end
""",
        complejidad_esperada="O(log(n))",
        descripcion="Algoritmo de exponenciación rápida"
    )
    
    # PRUEBA 15: Procesamiento de arreglo bidimensional
    suite.agregar_prueba(
        nombre="Procesamiento_Matriz_Completa",
        pseudocodigo="""
begin
    for fila ← 1 to n do
    begin
        suma_fila ← 0
        for col ← 1 to n do
        begin
            suma_fila ← suma_fila + matriz[fila][col]
        end
        promedios[fila] ← suma_fila / n
    end
end
""",
        complejidad_esperada="O(n^2)",
        descripcion="Cálculo de promedio por fila en matriz"
    )
    
    return suite


# ============================================================================
# EJECUCIÓN DE LA SUITE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "█"*80)
    print(" "*20 + "SUITE COMPLETA DE PRUEBAS")
    print("█"*80 + "\n")
    
    suite = crear_suite_pruebas()
    
    # Ejecutar todas las pruebas
    # Cambiar exportar=True si deseas guardar cada reporte en un archivo
    resultados = suite.ejecutar_todas(exportar=False)
    
    print("\n\n" + "█"*80)
    print("SUITE DE PRUEBAS FINALIZADA")
    print("█"*80)