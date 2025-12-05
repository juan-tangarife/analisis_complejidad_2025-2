"""
Módulo para Análisis de Algoritmos Recursivos
Incluye:
1. Detección de llamadas recursivas
2. Construcción de relaciones de recurrencia
3. Método del árbol de recursión
4. Aplicación del Teorema Maestro
5. Resolución de recurrencias
"""

import re
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass
from main import Parser, ComplexityAnalyzer, Complejidad, ASTNode, ProgramNode


@dataclass
class RecursiveCall:
    """Representa una llamada recursiva"""
    procedure_name: str
    parameters: List[str]
    line_number: int
    size_reduction: str  # ej: "n/2", "n-1", etc.


@dataclass
class RecurrenceRelation:
    """Representa una relación de recurrencia T(n) = aT(n/b) + f(n)"""
    a: int  # Número de llamadas recursivas
    b: int  # Factor de reducción del problema
    f_n: Complejidad  # Trabajo no recursivo
    base_case: Complejidad  # Caso base
    relation_str: str  # Representación en texto


class RecursionAnalyzer:
    """
    Analizador especializado para algoritmos recursivos
    """
    
    def __init__(self):
        self.procedures = {}  # Almacena definiciones de procedimientos
        self.recursive_calls = []
        self.current_procedure = None
        self.analysis_steps= []  # Pasos detallados del análisis
    
    def parse_with_procedures(self, code: str) -> Dict[str, ProgramNode]:
        """
        Parsea código que incluye definiciones de procedimientos
        
        Formato esperado:
        procedure nombre(parametros)
        begin
            ...
        end
        """
        lines = code.strip().split('\n')
        procedures = {}
        i = 0
        
        while i < len(lines):
            line = lines[i].strip()
            
            # Detectar definición de procedimiento
            match = re.match(r'procedure\s+(\w+)\s*\((.*?)\)', line, re.IGNORECASE)
            if match:
                proc_name = match.group(1)
                parameters = [p.strip() for p in match.group(2).split(',') if p.strip()]
                
                # Extraer el cuerpo del procedimiento
                proc_body = []
                i += 1
                level = 0
                
                while i < len(lines):
                    current = lines[i].strip()
                    if current.lower() == 'begin':
                        level += 1
                        if level == 1:
                            i += 1
                            continue
                    elif current.lower() == 'end':
                        level -= 1
                        if level == 0:
                            break
                    
                    if level > 0:
                        proc_body.append(lines[i])
                    i += 1
                
                # Parsear el cuerpo
                parser = Parser('\n'.join(proc_body))
                ast = parser.parse()
                
                procedures[proc_name] = {
                    'name': proc_name,
                    'parameters': parameters,
                    'ast': ast,
                    'body': '\n'.join(proc_body)
                }
            
            i += 1
        
        self.procedures = procedures
        return procedures
    
    def detect_recursive_calls(self, ast: ASTNode, procedure_name: str) -> List[RecursiveCall]:
        """Detecta llamadas recursivas CON detección mejorada de if-else"""
        calls = []
        
        # Inicializar rastreador de variables
        if not hasattr(self, 'var_tracker'):
            from recursion_analyzer import VariableTracker  # o ImprovedVariableTracker
            self.var_tracker = VariableTracker()
        
        def traverse(node):
            # Rastrear asignaciones: medio ← (izq + der) / 2
            if hasattr(node, '__class__') and 'Assignment' in node.__class__.__name__:
                if hasattr(node, 'variable') and hasattr(node, 'expression'):
                    var_name = node.variable if isinstance(node.variable, str) else str(node.variable)
                    expr = node.expression if isinstance(node.expression, str) else str(node.expression)
                    self.var_tracker.track_assignment(var_name, expr)
                elif hasattr(node, 'text'):
                    match = re.match(r'(\w+)\s*←\s*(.+)', node.text)
                    if match:
                        var_name = match.group(1)
                        expr = match.group(2)
                        self.var_tracker.track_assignment(var_name, expr)
            
            # Buscar en statements
            if hasattr(node, 'statements'):
                for stmt in node.statements:
                    traverse(stmt)
            
            # CASO 1: ProcedureCallNode directo
            if hasattr(node, '__class__') and node.__class__.__name__ == 'ProcedureCallNode':
                if node.name == procedure_name:
                    from recursion_analyzer import RecursiveCall
                    calls.append(RecursiveCall(
                        procedure_name=procedure_name,
                        parameters=node.parameters,
                        line_number=node.line_number if hasattr(node, 'line_number') else 0,
                        size_reduction=self._detect_size_reduction(node.parameters)
                    ))
            
            # CASO 2: Dentro de texto
            if hasattr(node, 'text'):
                pattern = rf'call\s+{procedure_name}\s*\((.*?)\)'
                matches = re.finditer(pattern, node.text, re.IGNORECASE)
                
                for match in matches:
                    params_str = match.group(1)
                    params = [p.strip() for p in params_str.split(',')] if params_str else []
                    
                    from recursion_analyzer import RecursiveCall
                    calls.append(RecursiveCall(
                        procedure_name=procedure_name,
                        parameters=params,
                        line_number=node.line_number if hasattr(node, 'line_number') else 0,
                        size_reduction=self._detect_size_reduction(params)
                    ))
            
            # Buscar en estructuras
            if hasattr(node, 'body'):
                if isinstance(node.body, list):
                    for stmt in node.body:
                        traverse(stmt)
                else:
                    traverse(node.body)
            
            if hasattr(node, 'if_body'):
                for stmt in node.if_body:
                    traverse(stmt)
            
            if hasattr(node, 'else_body') and node.else_body:
                for stmt in node.else_body:
                    traverse(stmt)
        
        traverse(ast)
        
        # DETECCIÓN MEJORADA DE IF-ELSE
        if len(calls) >= 2:
            if ConditionalContext.are_mutually_exclusive(calls, ast, procedure_name):
                self.analysis_steps.append({
                    'tipo': 'Detección de Condicional Mutuamente Excluyente',
                    'codigo': 'if-else con llamadas recursivas',
                    'complejidad': '1 llamada activa (no 2)',
                    'explicacion': f'Las {len(calls)} llamadas recursivas están en ramas if-else mutuamente excluyentes, solo se ejecuta UNA por invocación',
                    'detalles': [f'Solo se cuenta 1 llamada recursiva efectiva (no {len(calls)})']
                })
                # Retornar solo 1 llamada
                calls = [calls[0]]
        
        if calls:
            self.analysis_steps.append({
                'tipo': 'Detección de Recursión',
                'codigo': f'procedure {procedure_name}(...)',
                'complejidad': f'{len(calls)} llamada(s) recursiva(s) efectiva(s)',
                'explicacion': f'Se encontraron {len(calls)} llamadas recursivas efectivas',
                'detalles': [f"Línea {c.line_number}: reducción tipo '{c.size_reduction}'" for c in calls]
            })
        
        return calls
    
    def _detect_size_reduction(self, parameters: List[str]) -> str:
        """Detecta cómo se reduce el tamaño del problema (con rastreo de variables)"""
        for param in parameters:
            param_lower = param.lower().strip()
            
            # PRIMERO: Extraer el nombre de la variable base del parámetro
            # Por ejemplo: "medio - 1" → extraer "medio"
            var_match = re.match(r'(\w+)', param_lower)
            if var_match:
                var_name = var_match.group(1)
                
                # Consultar si esta variable fue rastreada
                if hasattr(self, 'var_tracker'):
                    var_type = self.var_tracker.get_variable_type(var_name)
                    if var_type == 'divide':
                        return "divide"
                    elif var_type == 'decrease':
                        return "decrease"
            
            # SEGUNDO: detectar variables comunes de división
            if any(word in param_lower for word in ['mitad', 'medio', 'half', 'mid', 'pivote', 'pivot', 'partition']):
                return "divide"
            
            # TERCERO: n/2, n/3, etc. (división explícita en el parámetro)
            if '/' in param:
                return "divide"
            
            # CUARTO: n-1, n-2, etc.
            if ('-' in param or '+' in param) and any(char.isdigit() for char in param):
                # Verificar si la variable base es una división
                if var_match and hasattr(self, 'var_tracker'):
                    var_name = var_match.group(1)
                    if self.var_tracker.get_variable_type(var_name) == 'divide':
                        return "divide"  # medio - 1 donde medio = n/2 sigue siendo división
                return "decrease"
            
            # n*algo
            if '*' in param:
                return "multiply"
        
        return "unknown"
    
    def build_recurrence_relation(self, procedure_name: str) -> Optional[RecurrenceRelation]:
        """
        Construye la relación de recurrencia para un procedimiento recursivo
        """
        if procedure_name not in self.procedures:
            return None
        
        proc = self.procedures[procedure_name]
        ast = proc['ast']
        
        # Detectar llamadas recursivas
        recursive_calls = self.detect_recursive_calls(ast, procedure_name)
        
        if not recursive_calls:
            return None  # No es recursivo
        
        # Contar llamadas recursivas (a)
        a = len(recursive_calls)
        
        # Detectar factor de división (b)
        b = self._infer_division_factor(recursive_calls)
        
        # Calcular trabajo no recursivo f(n)
        analyzer = ComplexityAnalyzer()
        work = analyzer.analyze(ast)
        f_n = work['peor_obj']

        pasos_no_recursivos = self._filter_recursive_steps(work['pasos'], procedure_name)

        self.analysis_steps.append({
            'tipo': 'Análisis del Trabajo No Recursivo',
            'codigo': 'Cuerpo del procedimiento (sin recursión)',
            'complejidad': f'O({f_n})',
            'explicacion': f'Trabajo realizado en cada llamada (excluyendo llamadas recursivas)',
            'detalles': pasos_no_recursivos  # ← Usar filtrados
        })

        # Construir string de la relación
        if b > 1:
            relation_str = f"T(n) = {a}T(n/{b}) + {f_n}"
        else:
            relation_str = f"T(n) = {a}T(n-{b}) + {f_n}"
        
        self.analysis_steps.append({
            'tipo': 'Relación de Recurrencia',
            'codigo': relation_str,
            'complejidad': f'a={a}, b={b}, f(n)=O({f_n})',
            'explicacion': f'Relación construida: {a} llamadas recursivas, división por {b}, trabajo no recursivo O({f_n})',
            'detalles': {
                'llamadas_recursivas': a,
                'factor_division': b,
                'trabajo_no_recursivo': str(f_n)
            }
        })
        
        return RecurrenceRelation(
            a=a,
            b=b,
            f_n=f_n,
            base_case=Complejidad(),  # O(1)
            relation_str=relation_str
        )
    
    def _filter_recursive_steps(self, steps: List[Dict], procedure_name: str) -> List[Dict]:
        """
        Filtra las llamadas recursivas de los pasos del análisis iterativo
        """
        filtered = []

        pattern = rf'\bcall\s+{re.escape(procedure_name)}\s*\('
        
        for paso in steps:
            codigo = paso.get('codigo', '').lower()
            # Buscar si contiene una llamada recursiva
            if re.search(pattern, codigo, re.IGNORECASE):
                # Crear una copia para no modificar el original
                paso_marcado = paso.copy()
                paso_marcado['tipo'] = f"{paso['tipo']} (Recursiva)"
                paso_marcado['complejidad'] = 'T(n) - Recursivo'
                paso_marcado['explicacion'] = f"Esta línea contiene llamada recursiva a {procedure_name}."
                paso_marcado['es_recursiva'] = True  # Flag para el frontend
                filtered.append(paso_marcado)
            else:
               # Marcar explícitamente como NO recursiva
                paso_copia = paso.copy()
                paso_copia['es_recursiva'] = False
                filtered.append(paso_copia)
        
        return filtered

    def _infer_division_factor(self, calls: List[RecursiveCall]) -> int:
        """Infiere el factor de división del problema"""
        for call in calls:
            if call.size_reduction == "divide":
                # Buscar el divisor en los parámetros
                for param in call.parameters:
                    match = re.search(r'/\s*(\d+)', param)
                    if match:
                        return int(match.group(1))
                return 2  # Asumimos división por 2 por defecto
            elif call.size_reduction == "decrease":
                return 1  # Decremento
        
        return 2  # Por defecto
    
    def solve_recurrence(self, relation: RecurrenceRelation) -> Tuple[Complejidad, str]:
        """
        Resuelve la recurrencia usando el método más apropiado
        """
        a = relation.a
        b = relation.b
        
        # Decidir qué método usar
        if b <= 1:
            # Recurrencia con decrementos: usar método de sustitución
            return self._solve_by_substitution(relation)
        else:
            # Recurrencia con divisiones: intentar Teorema Maestro
            if self._can_apply_master_theorem(relation):
                return self.apply_master_theorem(relation)
            else:
                # Si no aplica Teorema Maestro, usar árbol de recursión
                return self._solve_by_recursion_tree(relation)
    
    def _can_apply_master_theorem(self, relation: RecurrenceRelation) -> bool:
        """Verifica si se puede aplicar el Teorema Maestro"""
        return relation.a >= 1 and relation.b > 1
    
    def apply_master_theorem(self, relation: RecurrenceRelation) -> Tuple[Complejidad, str]:
        """
        Aplica el Teorema Maestro para resolver la recurrencia
        
        Teorema Maestro: T(n) = aT(n/b) + f(n) donde a≥1, b>1
        
        Caso 1: Si f(n) = O(n^(log_b(a) - ε)) para ε>0
                entonces T(n) = Θ(n^(log_b(a)))
        
        Caso 2: Si f(n) = Θ(n^(log_b(a)))
                entonces T(n) = Θ(n^(log_b(a)) * log(n))
        
        Caso 3: Si f(n) = Ω(n^(log_b(a) + ε)) para ε>0
                entonces T(n) = Θ(f(n))
        """
        import math
        
        a = relation.a
        b = relation.b
        f_n = relation.f_n
        
        # CASO ESPECIAL: b = 1 (decrementos, no divisiones)
        # El Teorema Maestro NO aplica aquí
        if b <= 1:
            return self._solve_decrement_recurrence(relation)
        
        # Calcular log_b(a)
        log_b_a = math.log(a) / math.log(b)
        
        # Comparar f(n) con n^(log_b(a))
        f_degree = f_n.grado
        
        explicacion = f"Teorema Maestro:\n"
        explicacion += f"  a = {a} (llamadas recursivas)\n"
        explicacion += f"  b = {b} (factor de división)\n"
        explicacion += f"  f(n) = {f_n} (trabajo no recursivo)\n"
        explicacion += f"  log_b(a) = log_{b}({a}) = {log_b_a:.2f}\n\n"
        
        # Caso 1: f(n) es polinomialmente menor
        if f_degree < log_b_a - 0.1:
            resultado = Complejidad(grado=int(math.ceil(log_b_a)))
            explicacion += f"Caso 1: f(n) < n^{log_b_a:.2f}\n"
            explicacion += f"Resultado: T(n) = Θ(n^{int(math.ceil(log_b_a))})"

            self.analysis_steps.append({
                'tipo': 'Teorema Maestro - Caso 1',
                'codigo': f'f(n) < n^{log_b_a:.2f}',
                'complejidad': f'Θ({resultado})',
                'explicacion': 'El trabajo recursivo domina sobre el trabajo no recursivo',
                'detalles': explicacion
            })

            return resultado, explicacion
        
        # Caso 2: f(n) es del mismo orden
        elif abs(f_degree - log_b_a) < 0.1:
            resultado = Complejidad(grado=f_degree, log_factor=1)
            explicacion += f"Caso 2: f(n) = Θ(n^{log_b_a:.2f})\n"
            explicacion += f"Resultado: T(n) = Θ({resultado})"

            self.analysis_steps.append({
                'tipo': 'Teorema Maestro - Caso 2',
                'codigo': f'f(n) = n^{log_b_a:.2f}',
                'complejidad': f'Θ({resultado})',
                'explicacion': 'El trabajo recursivo es igual que el trabajo no recursivo',
                'detalles': explicacion
            })

            return resultado, explicacion
        
        # Caso 3: f(n) domina
        else:
            resultado = f_n
            explicacion += f"Caso 3: f(n) > n^{log_b_a:.2f}\n"
            explicacion += f"Resultado: T(n) = Θ({resultado})"

            self.analysis_steps.append({
                'tipo': 'Teorema Maestro - Caso 3',
                'codigo': f'f(n) > n^{log_b_a:.2f}',
                'complejidad': f'Θ({resultado})',
                'explicacion': 'El trabajo no recursivo domina sobre el trabajo recursivo',
                'detalles': explicacion
            })

            return resultado, explicacion
    
    def _solve_decrement_recurrence(self, relation: RecurrenceRelation) -> Tuple[Complejidad, str]:
        """
        Resuelve recurrencias con decrementos (T(n) = aT(n-k) + f(n))
        donde el Teorema Maestro no aplica
        """
        a = relation.a
        f_n = relation.f_n
        
        explicacion = f"Recurrencia con Decremento:\n"
        explicacion += f"  Relación: {relation.relation_str}\n"
        explicacion += f"  a = {a} (llamadas recursivas)\n"
        explicacion += f"  Forma: T(n) = {a}T(n-k) + f(n)\n\n"
        
        # Casos comunes de decrementos
        if a == 1:
            # T(n) = T(n-1) + f(n)
            # Esto expande a: f(n) + f(n-1) + f(n-2) + ... + f(1)
            if f_n.grado == 0:
                # f(n) = O(1) → T(n) = O(n)
                resultado = Complejidad(grado=1)
                explicacion += "Caso: T(n) = T(n-1) + O(1)\n"
                explicacion += "Expansión: O(1) + O(1) + ... + O(1) = n veces\n"
                explicacion += "Resultado: T(n) = Θ(n)"
            elif f_n.grado == 1:
                # f(n) = O(n) → T(n) = O(n²)
                resultado = Complejidad(grado=2)
                explicacion += "Caso: T(n) = T(n-1) + O(n)\n"
                explicacion += "Expansión: n + (n-1) + (n-2) + ... + 1 = Σn\n"
                explicacion += "Resultado: T(n) = Θ(n²)"
            else:
                # f(n) = O(n^k) → T(n) = O(n^(k+1))
                resultado = Complejidad(grado=f_n.grado + 1)
                explicacion += f"Caso: T(n) = T(n-1) + O(n^{f_n.grado})\n"
                explicacion += f"Resultado: T(n) = Θ(n^{f_n.grado + 1})"
        
        elif a == 2:
            # T(n) = 2T(n-1) + f(n)
            # Comportamiento exponencial
            if f_n.grado == 0:
                resultado = Complejidad(grado=0)  # Usaremos representación especial
                explicacion += "Caso: T(n) = 2T(n-1) + O(1)\n"
                explicacion += "Expansión: 2^0 + 2^1 + 2^2 + ... + 2^n\n"
                explicacion += "Resultado: T(n) = Θ(2^n) - EXPONENCIAL"
                # Para exponencial, devolvemos algo reconocible
                resultado = Complejidad(grado=99, log_factor=0)  # Marca especial
            else:
                resultado = Complejidad(grado=99)
                explicacion += "Caso: T(n) = 2T(n-1) + f(n)\n"
                explicacion += "Resultado: T(n) = Θ(2^n) - EXPONENCIAL"
        
        else:
            # Caso general: a > 2
            resultado = Complejidad(grado=99)
            explicacion += f"Caso: T(n) = {a}T(n-1) + f(n)\n"
            explicacion += f"Resultado: T(n) = Θ({a}^n) - EXPONENCIAL"
        
        self.analysis_steps.append({
            'tipo': 'Resolución por Decremento',
            'codigo': relation.relation_str,
            'complejidad': str(resultado) if resultado.grado != 99 else f'{a}^n',
            'explicacion': explicacion,
            'metodo': 'Sustitución/Iteración'
        })

        return resultado, explicacion
    
    def _solve_by_substitution(self, relation: RecurrenceRelation) -> Tuple[Complejidad, str]:
        """
        Método de Sustitución/Iteración para recurrencias con decrementos
        """
        # Esta es la MISMA lógica que _solve_decrement_recurrence
        return self._solve_decrement_recurrence(relation)
    
    def generate_recursion_tree(self, relation: RecurrenceRelation, depth: int = 4) -> str:
        """
        Genera una representación ASCII del árbol de recursión
        """
        tree = []
        tree.append("╔═══════════════════════════════════════════════════════════╗")
        tree.append("║              ÁRBOL DE RECURSIÓN                           ║")
        tree.append("╚═══════════════════════════════════════════════════════════╝")
        tree.append("")
        tree.append(f"Relación: {relation.relation_str}")
        tree.append("")
        
        def draw_level(level: int, size: str, indent: int = 0):
            if level > depth:
                return
            
            prefix = "  " * indent
            
            # Nodo actual
            work = f"O({relation.f_n})" if level > 0 else f"O({relation.f_n})"
            tree.append(f"{prefix}T({size}): {work}")
            
            # Hijos (llamadas recursivas)
            if level < depth:
                for i in range(relation.a):
                    if relation.b > 1:
                        child_size = f"{size}/{relation.b}"
                    else:
                        child_size = f"{size}-1"
                    
                    tree.append(f"{prefix}  │")
                    if i < relation.a - 1:
                        tree.append(f"{prefix}  ├─── ")
                    else:
                        tree.append(f"{prefix}  └─── ")
                    
                    draw_level(level + 1, child_size, indent + 1)
        
        draw_level(0, "n", 0)
        
        tree.append("")
        tree.append("Niveles del árbol:")
        for i in range(depth + 1):
            nodos = relation.a ** i
            if relation.b > 1:
                trabajo_nivel = f"{relation.f_n} * {relation.a}^{i} / {relation.b}^{i}"
            else:
                trabajo_nivel = f"{relation.f_n} * {relation.a}^{i}"
            tree.append(f"  Nivel {i}: {nodos} nodos, trabajo = {trabajo_nivel}")
        
        return "\n".join(tree)
    
    def analyze_recursive_algorithm(self, code: str, procedure_name: str) -> Dict:
        """
        Análisis completo de un algoritmo recursivo
        """

        self.analysis_steps.clear()  # Limpiar pasos previos

        # Parsear procedimientos
        procedures = self.parse_with_procedures(code)
        
        if procedure_name not in procedures:
            return {
                'error': f"Procedimiento '{procedure_name}' no encontrado",
                'is_recursive': False
            }
        
        # Construir relación de recurrencia
        relation = self.build_recurrence_relation(procedure_name)
        
        if not relation:
            return {
                'error': f"El procedimiento '{procedure_name}' no es recursivo",
                'is_recursive': False
            }
        
        # Aplicar Teorema Maestro
        complejidad, explicacion = self.solve_recurrence(relation)
        
        # Manejar complejidad exponencial (marca especial con grado=99)
        if complejidad.grado == 99:
            complejidad_str = f"Θ({relation.a}^n)"
        else:
            complejidad_str = f"Θ({complejidad})"
        
        # Generar árbol de recursión
        arbol = self.generate_recursion_tree(relation)
        arbol_graphviz = self.generate_graphviz_tree(relation)
        
        return {
            'is_recursive': True,
            'procedure_name': procedure_name,
            'recurrence_relation': relation.relation_str,
            'a': relation.a,
            'b': relation.b,
            'f_n': str(relation.f_n),
            'complexity': complejidad_str,
            'master_theorem_explanation': explicacion,
            'recursion_tree': arbol,
            'recursion_tree_graphviz': arbol_graphviz,
            'raw_complexity': complejidad,
            'pasos': self.analysis_steps
        }
    
    def generate_graphviz_tree(self, relation: RecurrenceRelation, depth: int = 4):
        """
        Genera un árbol de recursión usando Graphviz
        """
        try:
            import graphviz
        except ImportError:
            return None
        
        dot = graphviz.Digraph(comment='Árbol de Recursión')
        dot.attr(rankdir='TB', bgcolor='transparent')
        dot.attr('node', shape='box', style='filled,rounded', fontname='Arial', fontsize='12')
        dot.attr('edge', color='#888888')
        
        node_id = [0]
    
        def add_node(level: int, size: str, parent_id: int = None):
            if level > depth:
                return
            
            current_id = node_id[0]
            node_id[0] += 1
            
            # Colores según nivel
            if level == 0:
                color = '#4CAF50'
                fontcolor = 'white'
                label = f"T({size})\\nTrabajo: O({relation.f_n})"
            elif level == depth:
                color = '#FF9800'
                fontcolor = 'white'
                label = f"T(1)\\nCaso Base: O(1)"
            else:
                color = '#2196F3'
                fontcolor = 'white'
                label = f"T({size})\\nO({relation.f_n})"
            
            dot.node(str(current_id), label, fillcolor=color, fontcolor=fontcolor)
            
            if parent_id is not None:
                dot.edge(str(parent_id), str(current_id))
            
            if level < depth:
                for i in range(relation.a):
                    if relation.b > 1:
                        child_size = f"{size}/{relation.b}"
                    else:
                        child_size = f"{size}-{relation.b}"
                    add_node(level + 1, child_size, current_id)
        
        add_node(0, "n")
        
        # Agregar nota al pie
        dot.node('legend', 
                f'Relación: {relation.relation_str}', 
                shape='note', 
                fillcolor='#f0f0f0', 
                fontcolor='black')
        
        return dot
    
    def improved_detect_size_reduction(self, parameters: List[str]) -> str:
        """Detecta cómo se reduce el tamaño del problema (con rastreo de variables)"""
        for param in parameters:
            param_lower = param.lower().strip()
            
            # PRIMERO: Consultar si la variable fue rastreada
            if hasattr(self, 'var_tracker'):
                var_type = self.var_tracker.get_variable_type(param_lower)
                if var_type != 'unknown':
                    return var_type
            
            # SEGUNDO: detectar variables comunes de división
            if param_lower in ['mitad', 'medio', 'half', 'mid']:
                return "divide"
            
            # TERCERO: n/2, n/3, etc.
            if '/' in param:
                return "divide"
            
            # CUARTO: n-1, n-2, etc. (CORREGIDO)
            if ('-' in param or '+' in param) and any(char.isdigit() for char in param):
                return "decrease"
            
            # n*algo
            if '*' in param:
                return "multiply"
        
        return "unknown"

def improved_detect_recursive_calls(self, ast, procedure_name: str):
    """Detecta llamadas recursivas Y rastrea asignaciones de variables"""
    calls = []
    
    # Inicializar rastreador de variables
    if not hasattr(self, 'var_tracker'):
        self.var_tracker = VariableTracker()
    
    def traverse(node):
        # Rastrear asignaciones: medio ← (izq + der) / 2
        if hasattr(node, '__class__') and 'Assignment' in node.__class__.__name__:
            if hasattr(node, 'variable') and hasattr(node, 'expression'):
                var_name = node.variable if isinstance(node.variable, str) else str(node.variable)
                expr = node.expression if isinstance(node.expression, str) else str(node.expression)
                self.var_tracker.track_assignment(var_name, expr)
            elif hasattr(node, 'text'):
                # Parsear desde texto: "medio ← (izq + der) / 2"
                match = re.match(r'(\w+)\s*←\s*(.+)', node.text)
                if match:
                    var_name = match.group(1)
                    expr = match.group(2)
                    self.var_tracker.track_assignment(var_name, expr)
        
        # Buscar en statements del nodo
        if hasattr(node, 'statements'):
            for stmt in node.statements:
                traverse(stmt)
        
        # CASO 1: ProcedureCallNode directo
        if hasattr(node, '__class__') and node.__class__.__name__ == 'ProcedureCallNode':
            if node.name == procedure_name:
                calls.append({
                    'procedure_name': procedure_name,
                    'parameters': node.parameters,
                    'line_number': node.line_number if hasattr(node, 'line_number') else 0,
                    'size_reduction': self._detect_size_reduction(node.parameters)
                })
        
        # CASO 2: Dentro de texto de AssignmentNode
        if hasattr(node, 'text'):
            pattern = rf'call\s+{procedure_name}\s*\((.*?)\)'
            matches = re.finditer(pattern, node.text, re.IGNORECASE)
            
            for match in matches:
                params_str = match.group(1)
                params = [p.strip() for p in params_str.split(',')] if params_str else []
                
                size_reduction = self._detect_size_reduction(params)
                
                calls.append({
                    'procedure_name': procedure_name,
                    'parameters': params,
                    'line_number': node.line_number if hasattr(node, 'line_number') else 0,
                    'size_reduction': size_reduction
                })
        
        # Buscar en el cuerpo de estructuras
        if hasattr(node, 'body'):
            if isinstance(node.body, list):
                for stmt in node.body:
                    traverse(stmt)
            else:
                traverse(node.body)
        
        # Buscar en if_body y else_body
        if hasattr(node, 'if_body'):
            for stmt in node.if_body:
                traverse(stmt)
        
        if hasattr(node, 'else_body') and node.else_body:
            for stmt in node.else_body:
                traverse(stmt)
    
    traverse(ast)
    
    # IMPORTANTE: Detectar si están en if-else mutuamente excluyente
    if len(calls) == 2:
        if ConditionalContext.are_mutually_exclusive(calls, ast):
            self.analysis_steps.append({
                'tipo': 'Detección de Condicional Mutuamente Excluyente',
                'codigo': 'if-else con llamadas recursivas',
                'complejidad': '1 llamada activa (no 2)',
                'explicacion': 'Las 2 llamadas recursivas están en ramas if-else, solo se ejecuta UNA por invocación',
                'detalles': ['Solo se cuenta 1 llamada recursiva efectiva']
            })
            # Retornar solo 1 llamada (la primera, representativa)
            calls = [calls[0]]
    
    if calls:
        self.analysis_steps.append({
            'tipo': 'Detección de Recursión',
            'codigo': f'procedure {procedure_name}(...)',
            'complejidad': f'{len(calls)} llamada(s) recursiva(s) detectada(s)',
            'explicacion': f'Se encontraron {len(calls)} llamadas recursivas al procedimiento {procedure_name}',
            'detalles': [f"Línea {c['line_number']}: reducción tipo '{c['size_reduction']}'" for c in calls]
        })
    
    return calls

class VariableTracker:
    """Rastrea las asignaciones de variables para detectar divisiones"""
    
    def __init__(self):
        self.variables = {}  # {nombre_var: 'divide'|'decrease'|'unknown'}
    
    def track_assignment(self, var_name: str, expression: str):
        """Registra una asignación de variable"""
        var_name = var_name.strip().lower()
        expr_lower = expression.lower().strip()
        
        # Detectar división: medio ← (izq + der) / 2
        if '/' in expression:
            self.variables[var_name] = 'divide'
        # Detectar resta: temp ← n - 1
        elif '-' in expression and any(c.isdigit() for c in expression):
            self.variables[var_name] = 'decrease'
        # Detectar suma
        elif '+' in expression and any(c.isdigit() for c in expression):
            self.variables[var_name] = 'increase'
        else:
            self.variables[var_name] = 'unknown'
    
    def get_variable_type(self, var_name: str) -> str:
        """Obtiene el tipo de reducción de una variable"""
        return self.variables.get(var_name.strip().lower(), 'unknown')



class ConditionalContext:
    """Detecta si las llamadas recursivas están en ramas mutuamente excluyentes"""
    
    @staticmethod
    def are_mutually_exclusive(calls: List['RecursiveCall'], ast) -> bool:
        """
        Determina si las llamadas recursivas están en un if-else
        y por tanto solo se ejecuta una
        """
        if len(calls) != 2:
            return False
        
        # Verificar si ambas llamadas están en diferentes ramas de un if-else
        call1_in_if = False
        call2_in_else = False
        
        def check_if_else(node, depth=0):
            nonlocal call1_in_if, call2_in_else
            
            # Buscar nodos IfNode
            if hasattr(node, '__class__') and 'If' in node.__class__.__name__:
                # Revisar if_body
                if hasattr(node, 'if_body'):
                    if_body_text = str(node.if_body).lower()
                    if 'call' in if_body_text:
                        call1_in_if = True
                
                # Revisar else_body
                if hasattr(node, 'else_body') and node.else_body:
                    else_body_text = str(node.else_body).lower()
                    if 'call' in else_body_text:
                        call2_in_else = True
            
            # Recorrer hijos
            if hasattr(node, 'statements'):
                for stmt in node.statements:
                    check_if_else(stmt, depth + 1)
            
            if hasattr(node, 'body'):
                if isinstance(node.body, list):
                    for stmt in node.body:
                        check_if_else(stmt, depth + 1)
                else:
                    check_if_else(node.body, depth + 1)
        
        check_if_else(ast)
        
        return call1_in_if and call2_in_else

class ConditionalContext:
    """Detecta si las llamadas recursivas están en ramas mutuamente excluyentes"""
    
    @staticmethod
    def are_mutually_exclusive(calls: List, ast, procedure_name: str) -> bool:
        """
        Determina si las llamadas recursivas están en un if-else
        y por tanto solo se ejecuta una
        """
        if len(calls) != 2:
            return False
        
        # Obtener líneas de las llamadas
        line1 = calls[0].line_number if hasattr(calls[0], 'line_number') else 0
        line2 = calls[1].line_number if hasattr(calls[1], 'line_number') else 0
        
        # Buscar nodos if que contienen estas llamadas
        if_nodes = []
        
        def find_if_nodes(node, parent_if=None):
            """Encuentra todos los nodos If y marca en qué rama están las llamadas"""
            # Detectar nodos If
            if hasattr(node, '__class__') and 'If' in node.__class__.__name__:
                if_info = {
                    'node': node,
                    'has_call_in_if': False,
                    'has_call_in_else': False,
                    'if_body': [],
                    'else_body': []
                }
                
                # Revisar if_body
                if hasattr(node, 'if_body'):
                    if_info['if_body'] = node.if_body
                    if_info['has_call_in_if'] = ConditionalContext._contains_recursive_call(
                        node.if_body, procedure_name
                    )
                
                # Revisar else_body
                if hasattr(node, 'else_body') and node.else_body:
                    if_info['else_body'] = node.else_body
                    if_info['has_call_in_else'] = ConditionalContext._contains_recursive_call(
                        node.else_body, procedure_name
                    )
                
                if_nodes.append(if_info)
                
                # Continuar buscando dentro de las ramas
                for stmt in if_info['if_body']:
                    find_if_nodes(stmt, if_info)
                for stmt in if_info['else_body']:
                    find_if_nodes(stmt, if_info)
            
            # Recorrer otros nodos
            if hasattr(node, 'statements'):
                for stmt in node.statements:
                    find_if_nodes(stmt, parent_if)
            
            if hasattr(node, 'body'):
                if isinstance(node.body, list):
                    for stmt in node.body:
                        find_if_nodes(stmt, parent_if)
                else:
                    find_if_nodes(node.body, parent_if)
        
        find_if_nodes(ast)
        
        # Verificar si algún if tiene llamadas en ambas ramas
        for if_info in if_nodes:
            if if_info['has_call_in_if'] and if_info['has_call_in_else']:
                return True
        
        return False
    
    @staticmethod
    def _contains_recursive_call(body: List, procedure_name: str) -> bool:
        """Verifica si un bloque de código contiene una llamada recursiva"""
        if not body:
            return False
        
        def search(nodes):
            if not isinstance(nodes, list):
                nodes = [nodes]
            
            for node in nodes:
                # Buscar en texto
                if hasattr(node, 'text'):
                    pattern = rf'\bcall\s+{re.escape(procedure_name)}\s*\('
                    if re.search(pattern, node.text, re.IGNORECASE):
                        return True
                
                # Buscar en ProcedureCallNode
                if hasattr(node, '__class__') and node.__class__.__name__ == 'ProcedureCallNode':
                    if hasattr(node, 'name') and node.name == procedure_name:
                        return True
                
                # Buscar recursivamente en estructuras
                if hasattr(node, 'statements'):
                    if search(node.statements):
                        return True
                
                if hasattr(node, 'body'):
                    body_to_search = node.body if isinstance(node.body, list) else [node.body]
                    if search(body_to_search):
                        return True
                
                if hasattr(node, 'if_body'):
                    if search(node.if_body):
                        return True
                
                if hasattr(node, 'else_body') and node.else_body:
                    if search(node.else_body):
                        return True
            
            return False
        
        return search(body)

# ============================================================================
# FUNCIÓN PRINCIPAL Y PRUEBAS
# ============================================================================

def analizar_algoritmo_recursivo(codigo: str, nombre_procedimiento: str, mostrar_reporte: bool = True) -> Dict:
    """
    Función principal para analizar un algoritmo recursivo
    
    Args:
        codigo: Código en formato de pseudocódigo con procedure
        nombre_procedimiento: Nombre del procedimiento a analizar
        mostrar_reporte: Si se debe imprimir el reporte en consola
    
    Returns:
        Dict con el análisis completo
    """
    try:
        analyzer = RecursionAnalyzer()
        resultado = analyzer.analyze_recursive_algorithm(codigo, nombre_procedimiento)
        
        # Si se pide mostrar reporte, generarlo
        if mostrar_reporte:
            if not resultado.get('is_recursive'):
                print(f"✗ Error: {resultado.get('error', 'Algoritmo no recursivo')}")
                return resultado
            
            # Generar reporte en consola
            print("="*80)
            print(f"ANÁLISIS DE ALGORITMO RECURSIVO: {nombre_procedimiento}")
            print("="*80)
            print()
            
            print("CÓDIGO ANALIZADO:")
            print("-"*80)
            print(codigo)
            print("-"*80)
            print()
            
            print("RELACIÓN DE RECURRENCIA:")
            print(f"  {resultado['recurrence_relation']}")
            print()
            
            print("PARÁMETROS:")
            print(f"  a = {resultado['a']} (número de llamadas recursivas)")
            print(f"  b = {resultado['b']} (factor de reducción)")
            print(f"  f(n) = {resultado['f_n']} (trabajo no recursivo)")
            print()
            
            print("APLICACIÓN DEL TEOREMA MAESTRO:")
            print("-"*80)
            print(resultado['master_theorem_explanation'])
            print("-"*80)
            print()
            
            print("COMPLEJIDAD FINAL:")
            print(f"  {resultado['complexity']}")
            print()
            
            print(resultado['recursion_tree'])
            print()
            print("-"*80)

            if 'pasos' in resultado and resultado['pasos']:
                print("ANÁLISIS PASO A PASO:")
                print("-"*80)
                for i, paso in enumerate(resultado['pasos'], 1):
                    print(f"\nPaso {i}: {paso['tipo']}")
                    print(f"  Código: {paso['codigo']}")
                    print(f"  Complejidad: {paso['complejidad']}")
                    print(f"  Explicación: {paso['explicacion']}")
                    if 'detalles' in paso:
                        if isinstance(paso['detalles'], list):
                            # Si es lista de diccionarios (pasos del análisis iterativo)
                            if paso['detalles'] and isinstance(paso['detalles'][0], dict):
                                print()
                                for sub_paso in paso['detalles']:
                                    indent = "  " * (sub_paso.get('profundidad', 0) + 2)
                                    linea = sub_paso.get('linea', '?')
                                    print(f"{indent}Línea {linea}: {sub_paso['tipo']}")
                                    print(f"{indent}  Código: {sub_paso['codigo']}")
                                    print(f"{indent}  Complejidad: {sub_paso['complejidad']}")
                                    print(f"{indent}  Explicación: {sub_paso['explicacion']}")
                                    print()
                            else:
                                # Lista de strings
                                for detalle in paso['detalles']:
                                    print(f"    • {detalle}")
                        elif isinstance(paso['detalles'], dict):
                            for key, val in paso['detalles'].items():
                                print(f"    • {key}: {val}")
                print("-"*80)
                print()

            print("="*80)
                
        return resultado
        
    except Exception as e:
        error_msg = f"Error al analizar el algoritmo: {e}"
        if mostrar_reporte:
            print(error_msg)
            import traceback
            traceback.print_exc()
        
        return {
            'is_recursive': False,
            'error': str(e)
        }
