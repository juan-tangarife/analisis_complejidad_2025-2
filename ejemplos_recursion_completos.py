"""
Ejemplos Completos de Análisis de Recursión
Incluye: Teorema Maestro, Sustitución, Árbol de Recursión
"""

from recursion_analyzer import analizar_algoritmo_recursivo


def ejemplo_teorema_maestro():
    """Ejemplos que usan el Teorema Maestro"""
    
    print("\n" + "="*80)
    print("MÉTODO 1: TEOREMA MAESTRO")
    print("="*80)
    print("\nEl Teorema Maestro aplica cuando: T(n) = aT(n/b) + f(n)")
    print("Donde a ≥ 1, b > 1")
    
    # Caso 1: Búsqueda Binaria
    print("\n" + "-"*80)
    print("Ejemplo 1.1: Búsqueda Binaria - T(n) = T(n/2) + O(1)")
    print("-"*80)
    
    codigo1 = """
procedure busquedaBinaria(A[], izq, der, x)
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
end
"""
    
    analizar_algoritmo_recursivo(codigo1, "busquedaBinaria")
    
    # Caso 2: Merge Sort
    print("\n" + "-"*80)
    print("Ejemplo 1.2: Merge Sort - T(n) = 2T(n/2) + O(n)")
    print("-"*80)
    
    codigo2 = """
procedure mergeSort(A[], izq, der)
begin
    if (izq < der) then
    begin
        medio ← (izq + der) / 2
        
        call mergeSort(A, izq, medio)
        call mergeSort(A, medio + 1, der)
        
        ► Mezclar O(n)
        for i ← izq to der do
        begin
            temp[i] ← A[i]
        end
    end
end
"""
    
    analizar_algoritmo_recursivo(codigo2, "mergeSort")
    
    # Caso 3: Multiplicación de Matrices (Strassen no optimizado)
    print("\n" + "-"*80)
    print("Ejemplo 1.3: Multiplicación Matrices - T(n) = 8T(n/2) + O(n²)")
    print("-"*80)
    
    codigo3 = """
procedure multiplicarMatrices(A[][], B[][], n)
begin
    if (n = 1) then
    begin
        return A[1][1] * B[1][1]
    end
    
    mitad ← n / 2
    
    call multiplicarMatrices(A, B, mitad)
    call multiplicarMatrices(A, B, mitad)
    call multiplicarMatrices(A, B, mitad)
    call multiplicarMatrices(A, B, mitad)
    call multiplicarMatrices(A, B, mitad)
    call multiplicarMatrices(A, B, mitad)
    call multiplicarMatrices(A, B, mitad)
    call multiplicarMatrices(A, B, mitad)
    
    ► Combinar O(n²)
    for i ← 1 to n do
    begin
        for j ← 1 to n do
        begin
            C[i][j] ← 0
        end
    end
end
"""
    
#     analizar_algoritmo_recursivo(codigo3, "multiplicarMatrices")


def ejemplo_metodo_sustitucion():
    """Ejemplos que usan el Método de Sustitución"""
    
    print("\n\n" + "="*80)
    print("MÉTODO 2: SUSTITUCIÓN (ITERACIÓN)")
    print("="*80)
    print("\nUsa expansión iterativa: T(n) = aT(n-k) + f(n)")
    print("Útil cuando hay decrementos, no divisiones")
    
    # Caso 1: Factorial
    print("\n" + "-"*80)
    print("Ejemplo 2.1: Factorial - T(n) = T(n-1) + O(1)")
    print("-"*80)
    
    codigo1 = """
procedure factorial(n)
begin
    if (n <= 1) then
    begin
        return 1
    end
    
    resultado ← n * call factorial(n - 1)
    return resultado
end
"""
    
    analizar_algoritmo_recursivo(codigo1, "factorial")
    
    # Caso 2: Suma de arreglo
    print("\n" + "-"*80)
    print("Ejemplo 2.2: Suma Recursiva - T(n) = T(n-1) + O(1)")
    print("-"*80)
    
    codigo2 = """
procedure sumaArreglo(A[], n)
begin
    if (n = 0) then
    begin
        return 0
    end
    
    resultado ← A[n] + call sumaArreglo(A, n - 1)
    return resultado
end
"""
    
    analizar_algoritmo_recursivo(codigo2, "sumaArreglo")
    
    # Caso 3: Fibonacci (exponencial)
    print("\n" + "-"*80)
    print("Ejemplo 2.3: Fibonacci - T(n) = 2T(n-1) + O(1)")
    print("-"*80)
    
    codigo3 = """
procedure fibonacci(n)
begin
    if (n <= 1) then
    begin
        return n
    end
    
    a ← call fibonacci(n - 1)
    b ← call fibonacci(n - 2)
    return a + b
end
"""
    
    analizar_algoritmo_recursivo(codigo3, "fibonacci")


def ejemplo_arbol_recursion():
    """Ejemplos usando visualización de árbol"""
    
    print("\n\n" + "="*80)
    print("MÉTODO 3: ÁRBOL DE RECURSIÓN")
    print("="*80)
    print("\nVisualiza cada nivel de recursión como un árbol")
    print("Útil para entender la estructura de las llamadas")
    
    # Caso 1: Torres de Hanoi
    print("\n" + "-"*80)
    print("Ejemplo 3.1: Torres de Hanoi - T(n) = 2T(n-1) + O(1)")
    print("-"*80)
    
    codigo1 = """
procedure hanoi(n, origen, destino, auxiliar)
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
end
"""
    
    analizar_algoritmo_recursivo(codigo1, "hanoi")
    
    # Caso 2: Quick Sort (caso promedio)
    print("\n" + "-"*80)
    print("Ejemplo 3.2: Quick Sort - T(n) = 2T(n/2) + O(n)")
    print("-"*80)
    
    codigo2 = """
procedure quickSort(A[], bajo, alto)
begin
    if (bajo < alto) then
    begin
        ► Partición O(n)
        pivote ← bajo
        for i ← bajo to alto do
        begin
            comparacion ← A[i]
        end
        
        call quickSort(A, bajo, pivote - 1)
        call quickSort(A, pivote + 1, alto)
    end
end
"""
    
    analizar_algoritmo_recursivo(codigo2, "quickSort")


def ejemplo_casos_especiales():
    """Casos especiales y trucos"""
    
    print("\n\n" + "="*80)
    print("CASOS ESPECIALES")
    print("="*80)
    
    # Caso 1: Potencia rápida
    print("\n" + "-"*80)
    print("Ejemplo 4.1: Potencia Rápida - T(n) = T(n/2) + O(1)")
    print("-"*80)
    
    codigo1 = """
procedure potencia(base, exponente)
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
end
"""
    
    analizar_algoritmo_recursivo(codigo1, "potencia")
    
    # Caso 2: Búsqueda Ternaria
    print("\n" + "-"*80)
    print("Ejemplo 4.2: Búsqueda Ternaria - T(n) = T(n/3) + O(1)")
    print("-"*80)
    
    codigo2 = """
procedure busquedaTernaria(A[], izq, der, x)
begin
    if (izq > der) then
    begin
        return -1
    end
    
    tercio1 ← izq + (der - izq) / 3
    tercio2 ← der - (der - izq) / 3
    
    if (A[tercio1] = x) then
    begin
        return tercio1
    end
    
    if (x < A[tercio1]) then
    begin
        call busquedaTernaria(A, izq, tercio1 - 1, x)
    end
    else
    begin
        call busquedaTernaria(A, tercio1 + 1, tercio2 - 1, x)
    end
end
"""
    
    analizar_algoritmo_recursivo(codigo2, "busquedaTernaria")


def comparacion_metodos():
    """Tabla comparativa de métodos"""
    
    print("\n\n" + "="*80)
    print("COMPARACIÓN DE MÉTODOS DE RESOLUCIÓN")
    print("="*80)
    
    print("""
┌─────────────────────┬──────────────────────┬────────────────────────────┐
│ Método              │ Cuándo Usar          │ Ejemplo                    │
├─────────────────────┼──────────────────────┼────────────────────────────┤
│ Teorema Maestro     │ T(n) = aT(n/b)+f(n)  │ Merge Sort, Búsq. Binaria │
│                     │ a≥1, b>1             │ T(n) = 2T(n/2) + O(n)     │
├─────────────────────┼──────────────────────┼────────────────────────────┤
│ Sustitución         │ T(n) = aT(n-k)+f(n)  │ Factorial, Fibonacci      │
│ (Iteración)         │ Decrementos          │ T(n) = T(n-1) + O(1)      │
├─────────────────────┼──────────────────────┼────────────────────────────┤
│ Árbol de Recursión  │ Visualizar niveles   │ Torres Hanoi, Quick Sort  │
│                     │ Casos complejos      │ Entender estructura       │
├─────────────────────┼──────────────────────┼────────────────────────────┤
│ Inducción           │ Verificar resultado  │ Demostrar corrección      │
│                     │ Casos no estándar    │ Post-análisis             │
└─────────────────────┴──────────────────────┴────────────────────────────┘

COMPLEJIDADES COMUNES:
  • T(n) = T(n/2) + O(1)      → O(log n)      [Búsqueda Binaria]
  • T(n) = 2T(n/2) + O(n)     → O(n log n)    [Merge Sort]
  • T(n) = 2T(n/2) + O(1)     → O(n)          [Recorrido de árbol]
  • T(n) = T(n-1) + O(1)      → O(n)          [Factorial]
  • T(n) = T(n-1) + O(n)      → O(n²)         [Selection Sort recursivo]
  • T(n) = 2T(n-1) + O(1)     → O(2^n)        [Fibonacci ingenuo]
  • T(n) = 8T(n/2) + O(n²)    → O(n³)         [Mult. Matrices estándar]
    """)


def menu_interactivo():
    """Menú para seleccionar ejemplos"""
    
    print("\n" + "█"*80)
    print(" "*15 + "ANÁLISIS DE ALGORITMOS RECURSIVOS")
    print(" "*20 + "Múltiples Métodos de Resolución")
    print("█"*80)
    
    opciones = {
        '1': ('Teorema Maestro', ejemplo_teorema_maestro),
        '2': ('Método de Sustitución', ejemplo_metodo_sustitucion),
        '3': ('Árbol de Recursión', ejemplo_arbol_recursion),
        '4': ('Casos Especiales', ejemplo_casos_especiales),
        '5': ('Comparación de Métodos', comparacion_metodos),
        '0': ('Ejecutar TODOS', None)
    }
    
    while True:
        print("\n" + "="*80)
        print("MENÚ DE EJEMPLOS")
        print("="*80)
        
        for key, (nombre, _) in opciones.items():
            print(f"  {key}. {nombre}")
        
        print("\n  q. Salir")
        print()
        
        opcion = input("Selecciona una opción: ").strip().lower()
        
        if opcion == 'q':
            print("\n¡Hasta luego!\n")
            break
        
        if opcion == '0':
            # Ejecutar todos
            for key in sorted(opciones.keys()):
                if key != '0':
                    _, funcion = opciones[key]
                    funcion()
                    input("\nPresiona ENTER para continuar...")
        elif opcion in opciones:
            _, funcion = opciones[opcion]
            if funcion:
                funcion()
                input("\nPresiona ENTER para continuar...")
        else:
            print("\n✗ Opción inválida")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Ejecutar ejemplo específico desde línea de comandos
        ejemplos_cmd = {
            '1': ejemplo_teorema_maestro,
            '2': ejemplo_metodo_sustitucion,
            '3': ejemplo_arbol_recursion,
            '4': ejemplo_casos_especiales,
            '5': comparacion_metodos
        }
        
        if sys.argv[1] in ejemplos_cmd:
            ejemplos_cmd[sys.argv[1]]()
        else:
            print(f"Ejemplo '{sys.argv[1]}' no encontrado")
            print("Uso: python ejemplos_recursion_completos.py [1-5]")
    else:
        # Menú interactivo
        menu_interactivo()