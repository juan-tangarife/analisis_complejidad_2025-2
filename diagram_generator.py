"""
Generador de Diagramas y Visualizaciones
Genera representaciones visuales del flujo de ejecución y complejidad
"""

from typing import List, Dict
from main import ASTNode, ForLoopNode, WhileLoopNode, IfNode, AssignmentNode, ProgramNode


class DiagramGenerator:
    """
    Genera diagramas de flujo y árbol de ejecución en formato texto/ASCII
    """
    
    def __init__(self):
        self.diagram_lines = []
        self.execution_tree = []
    
    def generar_diagrama_flujo(self, ast: ProgramNode) -> str:
        """
        Genera un diagrama de flujo del algoritmo
        
        Args:
            ast: Árbol de sintaxis abstracta
        
        Returns:
            Diagrama en formato texto
        """
        self.diagram_lines = []
        self.diagram_lines.append("╔═══════════════════════════════════════════════════════════╗")
        self.diagram_lines.append("║         DIAGRAMA DE FLUJO DEL ALGORITMO                  ║")
        self.diagram_lines.append("╚═══════════════════════════════════════════════════════════╝")
        self.diagram_lines.append("")
        self.diagram_lines.append("                        ┌─────┐")
        self.diagram_lines.append("                        │START│")
        self.diagram_lines.append("                        └──┬──┘")
        
        self._generar_nodos_flujo(ast.statements, indent=24)
        
        self.diagram_lines.append("                           │")
        self.diagram_lines.append("                        ┌──┴──┐")
        self.diagram_lines.append("                        │ END │")
        self.diagram_lines.append("                        └─────┘")
        
        return "\n".join(self.diagram_lines)
    
    def _generar_nodos_flujo(self, statements: List[ASTNode], indent: int = 0):
        """Genera recursivamente los nodos del diagrama de flujo"""
        for stmt in statements:
            if isinstance(stmt, AssignmentNode):
                self._add_proceso(stmt.text, indent)
            
            elif isinstance(stmt, ForLoopNode):
                self._add_loop_inicio(f"FOR {stmt.variable} ← {stmt.start} TO {stmt.limit}", indent)
                self._generar_nodos_flujo(stmt.body, indent)
                self._add_loop_fin(indent)
            
            elif isinstance(stmt, WhileLoopNode):
                self._add_decision(stmt.condition, indent)
                self.diagram_lines.append(" " * (indent - 10) + "True │")
                self._generar_nodos_flujo(stmt.body, indent)
                self._add_loop_back(indent)
                self.diagram_lines.append(" " * (indent - 10) + "False│")
            
            elif isinstance(stmt, IfNode):
                self._add_decision(stmt.condition, indent)
                self.diagram_lines.append(" " * (indent - 10) + "True │")
                self._generar_nodos_flujo(stmt.if_body, indent)
                if stmt.else_body:
                    self.diagram_lines.append(" " * (indent - 10) + "False│")
                    self._generar_nodos_flujo(stmt.else_body, indent)
    
    def _add_proceso(self, texto: str, indent: int):
        """Agrega un nodo de proceso (rectángulo)"""
        texto_corto = texto[:30] + "..." if len(texto) > 30 else texto
        padding = max(0, (40 - len(texto_corto)) // 2)
        
        self.diagram_lines.append(" " * indent + "│")
        self.diagram_lines.append(" " * (indent - 20) + "┌" + "─" * 40 + "┐")
        self.diagram_lines.append(" " * (indent - 20) + "│" + " " * padding + texto_corto + " " * (40 - padding - len(texto_corto)) + "│")
        self.diagram_lines.append(" " * (indent - 20) + "└" + "─" * 40 + "┘")
    
    def _add_decision(self, condicion: str, indent: int):
        """Agrega un nodo de decisión (rombo)"""
        self.diagram_lines.append(" " * indent + "│")
        self.diagram_lines.append(" " * (indent - 8) + "◆─────────◆")
        self.diagram_lines.append(" " * (indent - 10) + f"│{condicion[:18]:^18}│")
        self.diagram_lines.append(" " * (indent - 8) + "◆─────────◆")
    
    def _add_loop_inicio(self, texto: str, indent: int):
        """Agrega inicio de loop"""
        self.diagram_lines.append(" " * indent + "│")
        self.diagram_lines.append(" " * (indent - 15) + "╔" + "═" * 30 + "╗")
        self.diagram_lines.append(" " * (indent - 15) + "║" + f" {texto[:28]:<28}" + "║")
        self.diagram_lines.append(" " * (indent - 15) + "╚" + "═" * 30 + "╝")
    
    def _add_loop_fin(self, indent: int):
        """Agrega fin de loop"""
        self.diagram_lines.append(" " * indent + "│")
        self.diagram_lines.append(" " * (indent - 10) + "└──────┐")
        self.diagram_lines.append(" " * (indent + 5) + "│")
    
    def _add_loop_back(self, indent: int):
        """Agrega flecha de retorno del loop"""
        self.diagram_lines.append(" " * (indent - 10) + "┌──────┘")
        self.diagram_lines.append(" " * indent + "│")
    
    def generar_arbol_ejecucion(self, ast: ProgramNode, 
                                analisis_pasos: List[Dict]) -> str:
        """
        Genera un árbol de ejecución mostrando el orden de las operaciones
        
        Args:
            ast: Árbol de sintaxis abstracta
            analisis_pasos: Pasos del análisis de complejidad
        
        Returns:
            Árbol en formato texto
        """
        self.execution_tree = []
        self.execution_tree.append("╔═══════════════════════════════════════════════════════════╗")
        self.execution_tree.append("║         ÁRBOL DE EJECUCIÓN DEL ALGORITMO                  ║")
        self.execution_tree.append("╚═══════════════════════════════════════════════════════════╝")
        self.execution_tree.append("")
        self.execution_tree.append("Programa Principal")
        
        self._generar_nodos_arbol(analisis_pasos, nivel=0)
        
        return "\n".join(self.execution_tree)
    
    def _generar_nodos_arbol(self, pasos: List[Dict], nivel: int = 0):
        """Genera recursivamente el árbol de ejecución"""
        for i, paso in enumerate(pasos):
            es_ultimo = (i == len(pasos) - 1)
            prefijo = "└── " if es_ultimo else "├── "
            indent = "    " * nivel
            
            linea = f"{indent}{prefijo}[Línea {paso['linea']}] {paso['tipo']}: {paso['complejidad']}"
            self.execution_tree.append(linea)
            
            # Agregar explicación con más indentación
            if paso.get('explicacion'):
                sub_indent = "    " * (nivel + 1)
                sub_prefijo = "    " if es_ultimo else "│   "
                self.execution_tree.append(f"{indent}{sub_prefijo}└─ {paso['explicacion']}")
    
    def generar_tabla_complejidades(self, casos_prueba: List[Dict]) -> str:
        """
        Genera una tabla comparativa de complejidades para múltiples algoritmos
        
        Args:
            casos_prueba: Lista de diccionarios con nombre y complejidades
        
        Returns:
            Tabla en formato texto
        """
        tabla = []
        tabla.append("╔═══════════════════════════════════════════════════════════════════════════╗")
        tabla.append("║              TABLA COMPARATIVA DE COMPLEJIDADES                          ║")
        tabla.append("╠═══════════════════════════╦═══════════════╦═══════════════╦══════════════╣")
        tabla.append("║ Algoritmo                 ║ Mejor Caso    ║ Peor Caso     ║ Caso Prom.   ║")
        tabla.append("╠═══════════════════════════╬═══════════════╬═══════════════╬══════════════╣")
        
        for caso in casos_prueba:
            nombre = caso['nombre'][:25].ljust(25)
            mejor = caso.get('mejor', 'N/A')[:13].ljust(13)
            peor = caso.get('peor', 'N/A')[:13].ljust(13)
            promedio = caso.get('promedio', 'N/A')[:12].ljust(12)
            
            tabla.append(f"║ {nombre} ║ {mejor} ║ {peor} ║ {promedio} ║")
        
        tabla.append("╚═══════════════════════════╩═══════════════╩═══════════════╩══════════════╝")
        
        return "\n".join(tabla)
    
    def generar_grafico_complejidad_ascii(self, complejidad_str: str, n_values: List[int]) -> str:
        """
        Genera un gráfico ASCII mostrando el crecimiento de la complejidad
        
        Args:
            complejidad_str: String de complejidad (ej: "O(n^2)")
            n_values: Lista de valores de n para graficar
        
        Returns:
            Gráfico en formato ASCII
        """
        import re
        
        # Extraer el tipo de complejidad
        match = re.search(r'O\((.*?)\)', complejidad_str)
        if not match:
            return "No se pudo parsear la complejidad"
        
        comp = match.group(1)
        
        # Calcular valores
        valores = []
        for n in n_values:
            if comp == "1":
                valores.append(1)
            elif comp == "log(n)":
                import math
                valores.append(math.log2(n) if n > 0 else 0)
            elif comp == "n":
                valores.append(n)
            elif comp == "n·log(n)":
                import math
                valores.append(n * math.log2(n) if n > 0 else 0)
            elif "n^2" in comp:
                valores.append(n ** 2)
            elif "n^3" in comp:
                valores.append(n ** 3)
            else:
                valores.append(n)
        
        # Normalizar valores para el gráfico
        max_val = max(valores) if valores else 1
        altura = 20
        valores_norm = [int((v / max_val) * altura) for v in valores]
        
        # Generar gráfico
        grafico = []
        grafico.append("╔═══════════════════════════════════════════════════════════╗")
        grafico.append(f"║  CRECIMIENTO DE {complejidad_str:^40}║")
        grafico.append("╠═══════════════════════════════════════════════════════════╣")
        
        # Dibujar el gráfico
        for nivel in range(altura, -1, -1):
            linea = f"║ {max_val * nivel / altura:6.0f} │"
            for val_norm in valores_norm:
                if val_norm >= nivel:
                    linea += "██"
                else:
                    linea += "  "
            linea += " " * (50 - len(linea)) + "║"
            grafico.append(linea[:61] + "║")
        
        # Eje X
        grafico.append("║      └" + "─" * (len(n_values) * 2) + "──────────────────────────────║")
        eje_x = "║        "
        for n in n_values:
            eje_x += f"{n:2d}"
        eje_x += " " * (53 - len(eje_x)) + "║"
        grafico.append(eje_x)
        grafico.append("║                     Valor de n                            ║")
        grafico.append("╚═══════════════════════════════════════════════════════════╝")
        
        return "\n".join(grafico)
    
    def generar_resumen_visual(self, analisis: Dict, pseudocodigo: str) -> str:
        """
        Genera un resumen visual completo del análisis
        
        Args:
            analisis: Diccionario con el análisis completo
            pseudocodigo: El código analizado
        
        Returns:
            Resumen visual en formato texto
        """
        resumen = []
        resumen.append("\n" + "═" * 80)
        resumen.append("                     RESUMEN VISUAL DEL ANÁLISIS")
        resumen.append("═" * 80 + "\n")
        
        # Cuadro de resultados
        resumen.append("┌─────────────────────────────────────────────────────────────────┐")
        resumen.append("│                        RESULTADOS                               │")
        resumen.append("├─────────────────────────────────────────────────────────────────┤")
        resumen.append(f"│  Mejor Caso:     {analisis['mejor_caso']:<43}│")
        resumen.append(f"│  Peor Caso:      {analisis['peor_caso']:<43}│")
        resumen.append(f"│  Caso Promedio:  {analisis['caso_promedio']:<43}│")
        resumen.append("└─────────────────────────────────────────────────────────────────┘")
        resumen.append("")
        
        # Gráfico de crecimiento
        peor_caso = analisis['peor_caso']
        
        # Interpretación
        resumen.append("┌─────────────────────────────────────────────────────────────────┐")
        resumen.append("│                       INTERPRETACIÓN                            │")
        resumen.append("├─────────────────────────────────────────────────────────────────┤")
        
        interpretacion = self._interpretar_complejidad(peor_caso)
        for linea in interpretacion:
            resumen.append(f"│ {linea:<63}│")
        
        resumen.append("└─────────────────────────────────────────────────────────────────┘")
        
        return "\n".join(resumen)
    
    def _interpretar_complejidad(self, complejidad: str) -> List[str]:
        """Genera una interpretación en lenguaje natural de la complejidad"""
        interpretaciones = {
            "O(1)": [
                "✓ Excelente: Tiempo constante",
                "  El algoritmo toma el mismo tiempo sin importar n",
                "  Ejemplo: n=1000 → mismo tiempo que n=1"
            ],
            "O(log(n))": [
                "✓ Muy bueno: Tiempo logarítmico",
                "  Crece muy lentamente incluso con n grandes",
                "  Ejemplo: n=1000 → ~10 operaciones"
            ],
            "O(n)": [
                "✓ Bueno: Tiempo lineal",
                "  Las operaciones crecen proporcionalmente a n",
                "  Ejemplo: n=1000 → ~1000 operaciones"
            ],
            "O(n·log(n))": [
                "○ Aceptable: Tiempo linearítmico",
                "  Típico de algoritmos de ordenamiento eficientes",
                "  Ejemplo: n=1000 → ~10,000 operaciones"
            ],
            "O(n^2)": [
                "⚠ Moderado: Tiempo cuadrático",
                "  Crece rápidamente con n",
                "  Ejemplo: n=1000 → ~1,000,000 operaciones"
            ],
            "O(n^3)": [
                "✗ Lento: Tiempo cúbico",
                "  Solo eficiente para valores pequeños de n",
                "  Ejemplo: n=1000 → ~1,000,000,000 operaciones"
            ]
        }
        
        for patron, interp in interpretaciones.items():
            if patron in complejidad:
                return interp
        
        return ["Complejidad personalizada", f"  {complejidad}"]


# ============================================================================
# EJEMPLO DE USO
# ============================================================================

if __name__ == "__main__":
    from main import Parser, ComplexityAnalyzer
    
    print("="*80)
    print("GENERADOR DE DIAGRAMAS Y VISUALIZACIONES")
    print("="*80)
    
    # Algoritmo de ejemplo
    pseudocodigo = """
begin
    suma ← 0
    for i ← 1 to n do
    begin
        for j ← 1 to n do
        begin
            suma ← suma + 1
        end
    end
end
"""
    
    # Parsear y analizar
    parser = Parser(pseudocodigo)
    ast = parser.parse()
    
    analyzer = ComplexityAnalyzer()
    analisis = analyzer.analyze(ast)
    
    # Generar diagramas
    diagrams = DiagramGenerator()
    
    print("\n" + "█"*80)
    print("1. DIAGRAMA DE FLUJO")
    print("█"*80)
    print(diagrams.generar_diagrama_flujo(ast))
    
    print("\n" + "█"*80)
    print("2. ÁRBOL DE EJECUCIÓN")
    print("█"*80)
    print(diagrams.generar_arbol_ejecucion(ast, analisis['pasos']))
    
    print("\n" + "█"*80)
    print("3. RESUMEN VISUAL")
    print("█"*80)
    print(diagrams.generar_resumen_visual(analisis, pseudocodigo))
    
    print("\n" + "█"*80)
    print("4. TABLA COMPARATIVA")
    print("█"*80)
    
    casos_ejemplo = [
        {'nombre': 'Búsqueda Lineal', 'mejor': 'Ω(1)', 'peor': 'O(n)', 'promedio': 'Θ(n)'},
        {'nombre': 'Búsqueda Binaria', 'mejor': 'Ω(1)', 'peor': 'O(log(n))', 'promedio': 'Θ(log(n))'},
        {'nombre': 'Bubble Sort', 'mejor': 'Ω(n)', 'peor': 'O(n^2)', 'promedio': 'Θ(n^2)'},
        {'nombre': 'Quick Sort', 'mejor': 'Ω(n·log(n))', 'peor': 'O(n^2)', 'promedio': 'Θ(n·log(n))'},
        {'nombre': 'Algoritmo Actual', 'mejor': analisis['mejor_caso'], 'peor': analisis['peor_caso'], 'promedio': analisis['caso_promedio']}
    ]
    
    print(diagrams.generar_tabla_complejidades(casos_ejemplo))