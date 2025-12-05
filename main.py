"""
Analizador de Complejidades de Algoritmos
Análisis y Diseño de Algoritmos - Proyecto Final

Este sistema analiza algoritmos escritos en pseudocódigo y determina
su complejidad computacional en notaciones O, Ω y Θ.
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


# ============================================================================
# PARTE 1: DEFINICIÓN DE ESTRUCTURAS DE DATOS
# ============================================================================

class NodeType(Enum):
    """Tipos de nodos del AST"""
    PROGRAM = "program"
    ASSIGNMENT = "assignment"
    FOR_LOOP = "for_loop"
    WHILE_LOOP = "while_loop"
    REPEAT_LOOP = "repeat_loop"
    IF_STATEMENT = "if_statement"
    PROCEDURE_CALL = "procedure_call"
    RETURN = "return"


@dataclass
class Complejidad:
    """
    Representa la complejidad computacional de un algoritmo
    
    Atributos:
        grado: Exponente de n (ej: n^2 tiene grado=2)
        log_factor: Factor logarítmico (ej: n*log(n) tiene log_factor=1)
    """
    grado: int = 0
    log_factor: int = 0
    
    def __str__(self) -> str:
        """Representación en notación matemática"""
        if self.grado == 0 and self.log_factor == 0:
            return "1"
        
        if self.grado == 0:
            return "log(n)" if self.log_factor == 1 else f"log^{self.log_factor}(n)"
        
        term_n = "n" if self.grado == 1 else f"n^{self.grado}"
        
        if self.log_factor > 0:
            term_log = "log(n)" if self.log_factor == 1 else f"log^{self.log_factor}(n)"
            return f"{term_n}·{term_log}"
        
        return term_n
    
    def __add__(self, other: 'Complejidad') -> 'Complejidad':
        """Suma de complejidades (se toma la dominante)"""
        if self.grado > other.grado:
            return Complejidad(self.grado, self.log_factor)
        if other.grado > self.grado:
            return Complejidad(other.grado, other.log_factor)
        
        # Si tienen el mismo grado, tomamos el de mayor factor logarítmico
        if self.log_factor >= other.log_factor:
            return Complejidad(self.grado, self.log_factor)
        return Complejidad(other.grado, other.log_factor)
    
    def __mul__(self, other: 'Complejidad') -> 'Complejidad':
        """Multiplicación de complejidades"""
        return Complejidad(
            self.grado + other.grado,
            self.log_factor + other.log_factor
        )
    
    def __lt__(self, other: 'Complejidad') -> bool:
        """Comparación para ordenar complejidades"""
        if self.grado != other.grado:
            return self.grado < other.grado
        return self.log_factor < other.log_factor
    
    def __eq__(self, other: 'Complejidad') -> bool:
        """Igualdad de complejidades"""
        return self.grado == other.grado and self.log_factor == other.log_factor


class ASTNode:
    """Nodo base del Árbol de Sintaxis Abstracta"""
    def __init__(self, node_type: NodeType, line_number: int = 0):
        self.node_type = node_type
        self.line_number = line_number


class ProgramNode(ASTNode):
    """Nodo raíz del programa"""
    def __init__(self, statements: List[ASTNode]):
        super().__init__(NodeType.PROGRAM)
        self.statements = statements


class AssignmentNode(ASTNode):
    """Nodo de asignación"""
    def __init__(self, text: str, line_number: int):
        super().__init__(NodeType.ASSIGNMENT, line_number)
        self.text = text
        self.variable = self._extract_variable(text)
        self.expression = self._extract_expression(text)
    
    def _extract_variable(self, text: str) -> str:
        """Extrae el nombre de la variable"""
        match = re.match(r'(\w+)\s*←', text)
        return match.group(1) if match else ""
    
    def _extract_expression(self, text: str) -> str:
        """Extrae la expresión del lado derecho"""
        match = re.search(r'←\s*(.+)', text)
        return match.group(1).strip() if match else ""


class ForLoopNode(ASTNode):
    """Nodo de ciclo FOR"""
    def __init__(self, variable: str, start: str, limit: str, 
                 body: List[ASTNode], line_number: int):
        super().__init__(NodeType.FOR_LOOP, line_number)
        self.variable = variable
        self.start = start
        self.limit = limit
        self.body = body
        


class WhileLoopNode(ASTNode):
    """Nodo de ciclo WHILE"""
    def __init__(self, condition: str, body: List[ASTNode], line_number: int):
        super().__init__(NodeType.WHILE_LOOP, line_number)
        self.condition = condition
        self.body = body


class RepeatLoopNode(ASTNode):
    """Nodo de ciclo REPEAT-UNTIL"""
    def __init__(self, condition: str, body: List[ASTNode], line_number: int):
        super().__init__(NodeType.REPEAT_LOOP, line_number)
        self.condition = condition
        self.body = body


class IfNode(ASTNode):
    """Nodo de estructura condicional IF-THEN-ELSE"""
    def __init__(self, condition: str, if_body: List[ASTNode], 
                 else_body: Optional[List[ASTNode]], line_number: int):
        super().__init__(NodeType.IF_STATEMENT, line_number)
        self.condition = condition
        self.if_body = if_body
        self.else_body = else_body


class ProcedureCallNode(ASTNode):
    """Nodo de llamada a procedimiento"""
    def __init__(self, name: str, parameters: List[str], line_number: int):
        super().__init__(NodeType.PROCEDURE_CALL, line_number)
        self.name = name
        self.parameters = parameters

class GraphNode:
    """Nodo que representa un grafo"""
    def __init__(self, name: str, num_nodes: int, directed: bool = False):
        self.name = name
        self.num_nodes = num_nodes
        self.directed = directed
        self.adjacency_list = None

class ForEachNode:
    """Nodo para iteración sobre colecciones (vecinos de un nodo)"""
    def __init__(self, variable: str, collection: str, body: List, line_number: int):
        self.variable = variable  # ej: "u"
        self.collection = collection  # ej: "G.adj[v]"
        self.body = body
        self.line_number = line_number

# ============================================================================
# PARTE 2: ANALIZADOR LÉXICO Y SINTÁCTICO (PARSER)
# ============================================================================

class Parser:
    """
    Analizador sintáctico que convierte pseudocódigo en AST
    """
    
    def __init__(self, code: str):
        self.lines = self._preprocess(code)
        self.current_line = 0
    
    def _preprocess(self, code: str) -> List[Tuple[int, str]]:
        """Preprocesa el código eliminando comentarios y líneas vacías"""
        lines = []
        for i, line in enumerate(code.split('\n'), 1):
            # Eliminar comentarios (después de ►)
            clean_line = line.split('►')[0].strip()
            
            # MANTENER begin y end, solo eliminar líneas VACÍAS
            if clean_line:
                lines.append((i, clean_line))
        
        return lines
    
    def parse(self) -> ProgramNode:
        """Parsea todo el programa y retorna el AST"""
        statements = []
        while self.current_line < len(self.lines):
            stmt = self._parse_statement()
            if stmt:
                statements.append(stmt)
        return ProgramNode(statements)
    
    def _parse_statement(self) -> Optional[ASTNode]:
        """Parsea una instrucción individual"""
        if self.current_line >= len(self.lines):
            return None
        
        line_num, line = self.lines[self.current_line]
        # Detectar FOR EACH
        if line.startswith('for each'):
            return self._parse_for_each_loop()
        
        # Detectar FOR
        if line.startswith('for'):
            return self._parse_for_loop()
        
        # Detectar WHILE
        if line.startswith('while'):
            return self._parse_while_loop()
        
        # Detectar REPEAT
        if line.startswith('repeat'):
            return self._parse_repeat_loop()
        
        # Detectar IF
        if line.startswith('if'):
            return self._parse_if_statement()
        
        # Detectar CALL - IMPORTANTE PARA RECURSIÓN
        if line.lower().startswith('call'):
            return self._parse_procedure_call()
        
        # Asignación (puede contener CALL dentro)
        if '←' in line:
            self.current_line += 1
            return AssignmentNode(line, line_num)
        

        
        # Línea no reconocida
        self.current_line += 1
        return None
    
    def _parse_for_loop(self) -> ForLoopNode:
        """Parsea un ciclo FOR"""
        line_num, line = self.lines[self.current_line]
        # MEJORAR: Aceptar variables como inicio, no solo números
        match = re.search(
            r'for\s+(\w+)\s*←\s*([\w\d]+)\s+to\s+([\w\d\s+\-*/().\[\]]+?)\s+do',
            line
        )
        if not match:
            raise SyntaxError(f"Línea {line_num}: FOR mal formado: '{line}'")
        variable = match.group(1)
        start = match.group(2)  # Ahora puede ser número o variable
        limit = match.group(3)
        # Avanzar a la siguiente línea (debería ser 'begin')
        self.current_line += 1
        # Verificar que hay un begin
        if self.current_line >= len(self.lines):
            return ForLoopNode(variable, start, limit, [], line_num)
        if self.lines[self.current_line][1] != 'begin':
            # Si no hay begin, el cuerpo está vacío o mal formado
            return ForLoopNode(variable, start, limit, [], line_num)
        # Parsear el cuerpo
        body = self._parse_block()
        return ForLoopNode(variable, start, limit, body, line_num)
    
    def _parse_for_each_loop(self):
        """
        Parsea: for each u in G.adj[v] do
        """
        line_num, line = self.lines[self.current_line]
        
        match = re.search(
            r'for\s+each\s+(\w+)\s+in\s+([\w.\[\]]+)\s+do',
            line
        )
        
        if not match:
            raise SyntaxError(f"Línea {line_num}: FOR EACH mal formado")
        
        variable = match.group(1)
        collection = match.group(2)
        
        self.current_line += 1
        body = self._parse_block()
        
        return ForEachNode(variable, collection, body, line_num)

    def _parse_while_loop(self) -> WhileLoopNode:
        """Parsea un ciclo WHILE"""
        line_num, line = self.lines[self.current_line]
        
        match = re.search(r'while\s+\((.+)\)\s+do', line)
        if not match:
            raise SyntaxError(f"Línea {line_num}: WHILE mal formado")
        
        condition = match.group(1)
        self.current_line += 1
        body = self._parse_block()
        
        return WhileLoopNode(condition, body, line_num)
    
    def _parse_repeat_loop(self) -> RepeatLoopNode:
        """Parsea un ciclo REPEAT-UNTIL"""
        line_num, line = self.lines[self.current_line]
        self.current_line += 1
        
        body = []
        while self.current_line < len(self.lines):
            _, current_line = self.lines[self.current_line]
            if current_line.startswith('until'):
                match = re.search(r'until\s+\((.+)\)', current_line)
                if not match:
                    raise SyntaxError(f"Línea {self.current_line}: UNTIL mal formado")
                condition = match.group(1)
                self.current_line += 1
                break
            stmt = self._parse_statement()
            if stmt:
                body.append(stmt)
        
        return RepeatLoopNode(condition, body, line_num)
    
    def _parse_if_statement(self) -> IfNode:
        """Parsea una estructura IF-THEN-ELSE"""
        line_num, line = self.lines[self.current_line]
        
        match = re.search(r'if\s+\((.+)\)\s+then', line)
        if not match:
            raise SyntaxError(f"Línea {line_num}: IF mal formado")
        
        condition = match.group(1)
        self.current_line += 1
        if_body = self._parse_block()
        
        # Verificar si hay ELSE
        else_body = None
        if (self.current_line < len(self.lines) and 
            self.lines[self.current_line][1] == 'else'):
            self.current_line += 1
            else_body = self._parse_block()
        
        return IfNode(condition, if_body, else_body, line_num)
    
    def _parse_procedure_call(self) -> ProcedureCallNode:
        """Parsea una llamada a procedimiento"""
        line_num, line = self.lines[self.current_line]
        
        match = re.search(r'call\s+(\w+)\s*\(([^)]*)\)', line, re.IGNORECASE)
        if not match:
            raise SyntaxError(f"Línea {line_num}: CALL mal formado")
        
        name = match.group(1)
        params_str = match.group(2)
        parameters = [p.strip() for p in params_str.split(',')] if params_str else []
        
        self.current_line += 1
        return ProcedureCallNode(name, parameters, line_num)
    
    def _parse_block(self) -> List[ASTNode]:
        """Parsea un bloque de código (entre begin...end)"""
        statements = []
        
        # Verificar que estamos en un begin
        if self.current_line >= len(self.lines):
            return statements
        
        if self.lines[self.current_line][1] != 'begin':
            return statements
        
        # Consumir el begin
        self.current_line += 1
        depth = 1
        
        while self.current_line < len(self.lines) and depth > 0:
            _, line = self.lines[self.current_line]
            
            # Verificar end
            if line == 'end':
                depth -= 1
                self.current_line += 1
                if depth == 0:
                    break
                continue
            
            # Verificar begin (bloques anidados)
            if line == 'begin':
                depth += 1
                self.current_line += 1
                continue
            
            # Parsear statement (esto puede ser FOR, WHILE, IF, asignación, etc.)
            stmt = self._parse_statement()
            if stmt:
                statements.append(stmt)
            # IMPORTANTE: _parse_statement ya avanza self.current_line
        
        return statements


# ============================================================================
# PARTE 3: ANALIZADOR DE COMPLEJIDAD
# ============================================================================

class ComplexityAnalyzer:
    """
    Analizador de complejidad computacional
    Calcula O, Ω y Θ para un algoritmo dado
    """
    
    def __init__(self):
        self.analysis_steps = []
    
    def analyze(self, ast: ProgramNode) -> Dict[str, any]:
        """
        Analiza el AST y retorna la complejidad
        
        Returns:
            Dict con 'peor_caso', 'mejor_caso', 'caso_promedio' y 'pasos'
        """
        self.analysis_steps = []
        result = self._analyze_node(ast)
        
        peor = result['peor']
        mejor = result['mejor']
        
        # Determinar tipo de estructura dominante
        tipo_estructura = self._detectar_tipo_estructura()
        
        # Calcular caso promedio REAL
        calculator = AverageComplexityCalculator()
        promedio = calculator.calcular_caso_promedio(peor, mejor, tipo_estructura)
        
        # Determinar notación del caso promedio
        if peor == mejor:
            caso_promedio_str = f"Θ({promedio})"
        else:
            # Si el promedio es igual al peor, usar O
            if promedio == peor:
                caso_promedio_str = f"O({promedio})"
            # Si el promedio es igual al mejor, usar Ω
            elif promedio == mejor:
                caso_promedio_str = f"Ω({promedio})"
            # Caso general: promedio real calculado
            else:
                caso_promedio_str = f"Θ({promedio})"
        
        return {
            'peor_caso': f"O({peor})",
            'mejor_caso': f"Ω({mejor})",
            'caso_promedio': caso_promedio_str,
            'pasos': self.analysis_steps,
            'peor_obj': peor,
            'mejor_obj': mejor,
            'promedio_obj': promedio
        }
    
    def _analyze_node(self, node: ASTNode, depth: int = 0) -> Dict[str, Complejidad]:
        """Analiza un nodo del AST recursivamente"""
        
        if isinstance(node, ProgramNode):
            return self._analyze_program(node, depth)
        
        elif isinstance(node, AssignmentNode):
            return self._analyze_assignment(node, depth)
        
        elif isinstance(node, ForLoopNode):
            return self._analyze_for_loop(node, depth)
        
        elif isinstance(node, WhileLoopNode):
            return self._analyze_while_loop(node, depth)
        
        elif isinstance(node, RepeatLoopNode):
            return self._analyze_repeat_loop(node, depth)
        
        elif isinstance(node, IfNode):
            return self._analyze_if_statement(node, depth)
        
        elif isinstance(node, ProcedureCallNode):
            return self._analyze_procedure_call(node, depth)
        
        return {'peor': Complejidad(), 'mejor': Complejidad()}
    
    def _analyze_program(self, node: ProgramNode, depth: int) -> Dict[str, Complejidad]:
        """Analiza el programa completo"""
        peor = Complejidad()
        mejor = Complejidad()
        
        for i, stmt in enumerate(node.statements):
            
            result = self._analyze_node(stmt, depth)
            
            # SUMA: Para statements al mismo nivel (secuenciales)
            peor = peor + result['peor']
            mejor = mejor + result['mejor']
            
        return {'peor': peor, 'mejor': mejor}
    
    def _analyze_assignment(self, node: AssignmentNode, depth: int) -> Dict[str, Complejidad]:
        """Analiza una asignación (siempre O(1))"""
        self.analysis_steps.append({
            'linea': node.line_number,
            'tipo': 'Asignación',
            'codigo': node.text,
            'complejidad': 'O(1)',
            'explicacion': 'Operación de asignación en tiempo constante',
            'profundidad': depth
        })
        
        return {'peor': Complejidad(), 'mejor': Complejidad()}
    
    def _analyze_for_loop(self, node: ForLoopNode, depth: int) -> Dict[str, Complejidad]:
        """Analiza un ciclo FOR con detección inteligente de límites"""
        # Analizar el cuerpo del ciclo
        body_result = Complejidad()
        for i, stmt in enumerate(node.body):
            result = self._analyze_node(stmt, depth + 1)
            body_result = body_result + result['peor']
        
        # Detectar el tipo de límite
        limit_str = node.limit.lower()
        
        if limit_str == 'n' or 'length' or 'tam' in limit_str:
            iteraciones = Complejidad(grado=1)
            explicacion = f'Ciclo de n iteraciones × costo del cuerpo O({body_result})'
        elif limit_str in ['i', 'j', 'k', 'l', 'm'] or self._is_loop_variable(limit_str):
            iteraciones = Complejidad(grado=1)
            explicacion = f'Ciclo variable (hasta {limit_str})'
        elif limit_str.isdigit():
            limite_num = int(limit_str)
            iteraciones = Complejidad()
            explicacion = f'Ciclo constante de {limite_num} iteraciones'
        elif 'n' in limit_str:
            iteraciones = Complejidad(grado=1)
            explicacion = f'Ciclo de {limit_str} iteraciones'
        else:
            iteraciones = Complejidad(grado=1)
            explicacion = f'Ciclo de {limit_str} iteraciones'
        
        # MULTIPLICAR: iteraciones × costo_del_cuerpo
        peor = iteraciones * body_result
        mejor = iteraciones * body_result
        
        self.analysis_steps.append({
            'linea': node.line_number,
            'tipo': 'Ciclo FOR',
            'codigo': f'for {node.variable} ← {node.start} to {node.limit}',
            'complejidad': f'O({peor})',
            'explicacion': explicacion,
            'profundidad': depth,
            'limit_type': self._classify_limit_type(node.limit),
            'iterations': str(iteraciones)
        })
        return {'peor': peor, 'mejor': mejor}

    def _analyze_for_each_loop(self, node: ForEachNode, depth: int):
        """Analiza un ciclo FOR EACH sobre vecinos de un grafo"""
        
        # Analizar el cuerpo
        body_cost = Complejidad()
        for stmt in node.body:
            result = self._analyze_node(stmt, depth + 1)
            body_cost = body_cost + result['peor']
        
        # Detectar si es sobre grafo
        if 'adj' in node.collection.lower():
            # FOR EACH sobre vecinos de un nodo
            # Complejidad: O(grado del nodo)
            
            # Si está dentro de un FOR sobre todos los nodos → O(V + E)
            if depth > 0:
                # Revisar si el padre es un FOR sobre nodos
                # En ese caso, la suma de todos los grados = 2E (no dirigido) o E (dirigido)
                iteraciones = Complejidad(grado=1)  # Representa E/V promedio
                explicacion = f'FOR EACH sobre vecinos: suma total O(E) distribuido en V nodos'
            else:
                iteraciones = Complejidad(grado=1)
                explicacion = f'FOR EACH sobre vecinos de un nodo: O(grado)'
        else:
            # FOR EACH genérico sobre colección
            iteraciones = Complejidad(grado=1)
            explicacion = f'FOR EACH sobre colección: O(n)'
        
        peor = body_cost * iteraciones
        
        self.analysis_steps.append({
            'linea': node.line_number,
            'tipo': 'Ciclo FOR EACH',
            'codigo': f'for each {node.variable} in {node.collection}',
            'complejidad': f'O({peor})',
            'explicacion': explicacion,
            'profundidad': depth
        })
        
        return {'peor': peor, 'mejor': peor}

    def _is_loop_variable(self, var_name: str) -> bool:
        """Verifica si un nombre es típicamente una variable de ciclo"""
        # Variables comunes de ciclos
        loop_vars = ['i', 'j', 'k', 'l', 'm', 'p', 'q', 
                    'fila', 'columna', 'indice', 'contador']
        return var_name.lower() in loop_vars

    def _classify_limit_type(self, limit: str) -> str:
        """Clasifica el tipo de límite del ciclo"""
        limit_lower = limit.lower()
        
        if limit_lower == 'n' or 'length' in limit_lower:
            return 'linear_n'
        elif limit_lower.isdigit():
            return 'constant'
        elif limit_lower in ['i', 'j', 'k', 'l', 'm']:
            return 'variable_dependent'
        elif 'n' in limit_lower:
            return 'expression_n'
        else:
            return 'unknown'
    
    def _analyze_while_loop(self, node: WhileLoopNode, depth: int) -> Dict[str, Complejidad]:
        """Analiza un ciclo WHILE con detección mejorada de patrones"""
        
        # Analizar cuerpo
        body_cost = Complejidad()
        for stmt in node.body:
            result = self._analyze_node(stmt, depth + 1)
            body_cost = body_cost + result['peor']
        
        # Detectar patrón de iteración (MEJORADO - búsqueda profunda)
        pattern_info = self._detect_while_pattern_deep(node)
        
        if pattern_info['type'] == 'logarithmic':
            factor = pattern_info.get('factor', 2)
            iteraciones = Complejidad(log_factor=1)
            explicacion = f"Patrón logarítmico: variable multiplicada/dividida por {factor}"
        
        elif pattern_info['type'] == 'linear':
            increment = pattern_info.get('increment', 1)
            iteraciones = Complejidad(grado=1)
            explicacion = f"Patrón lineal: incremento de {increment}"
        
        else:
            # Por defecto, asumimos lineal
            iteraciones = Complejidad(grado=1)
            explicacion = "Patrón no detectado, asumiendo lineal (n iteraciones)"
        
        peor = body_cost * iteraciones
        mejor = body_cost * iteraciones
        
        self.analysis_steps.append({
            'linea': node.line_number,
            'tipo': 'Ciclo WHILE',
            'codigo': f'while ({node.condition})',
            'complejidad': f'O({peor})',
            'explicacion': explicacion,
            'profundidad': depth,
            'pattern': pattern_info['type'],
            'iterations': str(iteraciones),
            'body_cost': str(body_cost)
        })
        
        return {'peor': peor, 'mejor': mejor}
        
    def _analyze_repeat_loop(self, node: RepeatLoopNode, depth: int) -> Dict[str, Complejidad]:
        """Analiza un ciclo REPEAT-UNTIL"""
        # Similar a WHILE pero ejecuta al menos una vez
        body_result = Complejidad()
        for stmt in node.body:
            result = self._analyze_node(stmt, depth + 1)
            body_result = body_result + result['peor']
        
        is_logarithmic = self._detect_logarithmic_pattern(node.body)
        iteraciones = Complejidad(log_factor=1) if is_logarithmic else Complejidad(grado=1)
        
        peor = body_result * iteraciones
        mejor = body_result * iteraciones
        
        self.analysis_steps.append({
            'linea': node.line_number,
            'tipo': 'Ciclo REPEAT',
            'codigo': f'repeat...until ({node.condition})',
            'complejidad': f'O({peor})',
            'explicacion': 'Ciclo que ejecuta al menos una vez',
            'profundidad': depth
        })
        
        return {'peor': peor, 'mejor': mejor}
    
    def _analyze_if_statement(self, node: IfNode, depth: int) -> Dict[str, Complejidad]:
        """Analiza IF-THEN-ELSE tomando el máximo (peor caso)"""
        
        # Analizar rama IF
        if_cost = Complejidad()
        for stmt in node.if_body:
            result = self._analyze_node(stmt, depth + 1)
            if_cost = if_cost + result['peor']
        
        # Analizar rama ELSE
        else_cost = Complejidad()
        if node.else_body:
            for stmt in node.else_body:
                result = self._analyze_node(stmt, depth + 1)
                else_cost = else_cost + result['peor']
        
        # Peor caso: el mayor entre ambas ramas
        # IMPORTANTE: Para peor caso usamos el MÁXIMO
        if if_cost > else_cost:
            peor = if_cost
        else:
            peor = else_cost
        
        # Mejor caso: el menor
        if if_cost < else_cost:
            mejor = if_cost
        else:
            mejor = else_cost
        
        self.analysis_steps.append({
            'linea': node.line_number,
            'tipo': 'Condicional IF',
            'codigo': f'if ({node.condition})',
            'complejidad': f'O({peor})',
            'explicacion': f'Peor caso: max(O({if_cost}), O({else_cost})) = O({peor})',
            'profundidad': depth,
            'if_cost': str(if_cost),
            'else_cost': str(else_cost),
            'mejor_caso': str(mejor)
        })
        
        return {'peor': peor, 'mejor': mejor}
    
    def _analyze_procedure_call(self, node: ProcedureCallNode, depth: int) -> Dict[str, Complejidad]:
        """Analiza una llamada a procedimiento"""
        # Por defecto asumimos O(1), pero esto debería ser configurable
        self.analysis_steps.append({
            'linea': node.line_number,
            'tipo': 'Llamada a procedimiento',
            'codigo': f'call {node.name}({", ".join(node.parameters)})',
            'complejidad': 'O(1)',
            'explicacion': 'Asumiendo procedimiento en tiempo constante',
            'profundidad': depth
        })
        
        return {'peor': Complejidad(), 'mejor': Complejidad()}
    
    def _detect_logarithmic_pattern(self, statements: List[ASTNode]) -> bool:
        """
        Detecta si hay un patrón logarítmico en las asignaciones
        (ej: i ← i * 2, i ← i / 2)
        """
        for stmt in statements:
            if isinstance(stmt, AssignmentNode):
                # Buscar patrones como: var ← var * k o var ← var / k
                if re.search(r'\w+\s*←\s*\w+\s*[*/]\s*\d+', stmt.text):
                    return True
        return False

    def _detect_while_pattern_deep(self, node: WhileLoopNode) -> Dict:
        """
        Detecta patrones de WHILE, priorizando logarítmico sobre lineal
        """
        all_patterns = []
        
        def search_patterns(statements: List[ASTNode]):
            """Busca TODOS los patrones en cualquier nivel"""
            for stmt in statements:
                # Buscar en asignaciones
                if isinstance(stmt, AssignmentNode):
                    pattern = self._check_assignment_pattern(stmt.text)
                    if pattern['type'] != 'unknown':
                        all_patterns.append(pattern)
                
                # Buscar dentro de IF
                if isinstance(stmt, IfNode):
                    search_patterns(stmt.if_body)
                    if stmt.else_body:
                        search_patterns(stmt.else_body)
                
                # Buscar en ciclos anidados
                if isinstance(stmt, (ForLoopNode, WhileLoopNode, RepeatLoopNode)):
                    if hasattr(stmt, 'body') and isinstance(stmt.body, list):
                        search_patterns(stmt.body)
        
        # Extraer variable de la condición
        condition_var = self._extract_variable_from_condition(node.condition)
        
        # Buscar todos los patrones
        search_patterns(node.body)
        
        if not all_patterns:
            return {'type': 'unknown'}
        
        # PRIORIDAD 1: Buscar patrón logarítmico de la variable de la condición
        for pattern in all_patterns:
            if pattern['type'] == 'logarithmic' and pattern.get('variable') == condition_var:
                return pattern
        
        # PRIORIDAD 2: Cualquier patrón logarítmico
        for pattern in all_patterns:
            if pattern['type'] == 'logarithmic':
                return pattern
        
        # PRIORIDAD 3: Patrón lineal de la variable de la condición
        for pattern in all_patterns:
            if pattern['type'] == 'linear' and pattern.get('variable') == condition_var:
                return pattern
        
        # PRIORIDAD 4: Cualquier patrón lineal
        for pattern in all_patterns:
            if pattern['type'] == 'linear':
                return pattern
        
        return {'type': 'unknown'}
    
    def _check_assignment_pattern(self, assignment_text: str) -> Dict:
        """
        Verifica si una asignación tiene un patrón reconocible
        """
        text = assignment_text.strip()
        
        # Patrón 1: i ← i + k (lineal estándar)
        match = re.search(r'(\w+)\s*←\s*\1\s*\+\s*(\d+)', text)
        if match:
            return {
                'type': 'linear',
                'variable': match.group(1),
                'increment': int(match.group(2))
            }
        
        # Patrón 2: i ← i * k (logarítmico multiplicativo estándar)
        match = re.search(r'(\w+)\s*←\s*\1\s*\*\s*(\d+)', text)
        if match:
            return {
                'type': 'logarithmic',
                'variable': match.group(1),
                'factor': int(match.group(2)),
                'operation': 'multiply'
            }
        
        # Patrón 3: i ← i / k (logarítmico divisivo estándar)
        match = re.search(r'(\w+)\s*←\s*\1\s*/\s*(\d+)', text)
        if match:
            return {
                'type': 'logarithmic',
                'variable': match.group(1),
                'factor': int(match.group(2)),
                'operation': 'divide'
            }
        
        # Patrón 4: i ← algo / 2 (logarítmico - búsqueda binaria)
        # Detecta: der ← medio / 2, izq ← (izq + der) / 2, etc.
        match = re.search(r'(\w+)\s*←\s*.*?/\s*(\d+)', text)
        if match:
            var = match.group(1)
            divisor = int(match.group(2))
            # Solo considerar logarítmico si divide por 2 o más
            if divisor >= 2:
                return {
                    'type': 'logarithmic',
                    'variable': var,
                    'factor': divisor,
                    'operation': 'divide'
                }
        
        # Patrón 5: i ← algo * 2 (logarítmico multiplicativo - raro pero posible)
        match = re.search(r'(\w+)\s*←\s*.*?\*\s*(\d+)', text)
        if match:
            var = match.group(1)
            factor = int(match.group(2))
            # Solo considerar logarítmico si multiplica por 2 o más
            if factor >= 2:
                return {
                    'type': 'logarithmic',
                    'variable': var,
                    'factor': factor,
                    'operation': 'multiply'
                }
        
        # Patrón 6: i ← i div k (división entera)
        match = re.search(r'(\w+)\s*←\s*\1\s+div\s+(\d+)', text)
        if match:
            return {
                'type': 'logarithmic',
                'variable': match.group(1),
                'factor': int(match.group(2)),
                'operation': 'divide'
            }
        
        return {'type': 'unknown'}

    def _extract_variable_from_condition(self, condition: str) -> Optional[str]:
        """
        Extrae la variable principal de la condición del while
        Ejemplo: "i < n" → "i"
        """
        # Limpiar espacios
        condition = condition.strip()
        
        # Buscar variable antes de operador de comparación
        # Soporta: <, >, <=, >=, =, !=, ≤, ≥, ≠
        match = re.search(r'(\w+)\s*(<|>|<=|>=|=|!=|≤|≥|≠)', condition)
        if match:
            var = match.group(1)
            # Filtrar constantes conocidas
            if var.lower() not in ['n', 'true', 'false', 't', 'f']:
                return var
        
        return None
    
    def _detectar_tipo_estructura(self) -> str:
        """
        Detecta el tipo de estructura dominante del algoritmo
        para calcular mejor el caso promedio
        """
        # Contar tipos de estructuras
        condicionales = 0
        busquedas = 0
        
        for paso in self.analysis_steps:
            tipo = paso.get('tipo', '')
            
            if 'IF' in tipo or 'Condicional' in tipo:
                condicionales += 1
            
            if 'búsqueda' in paso.get('explicacion', '').lower():
                busquedas += 1
        
        # Determinar tipo dominante
        if busquedas > 0:
            return 'search'
        elif condicionales > len(self.analysis_steps) * 0.3:  # Más del 30% son condicionales
            return 'if'
        else:
            return 'general'
    
class AverageComplexityCalculator:
    """
    Calcula el caso promedio real usando análisis probabilístico
    """
    
    @staticmethod
    def calcular_caso_promedio(peor: Complejidad, mejor: Complejidad, 
                               tipo_estructura: str = 'general') -> Complejidad:
        """
        Calcula el caso promedio basado en análisis probabilístico
        
        Args:
            peor: Complejidad del peor caso
            mejor: Complejidad del mejor caso
            tipo_estructura: Tipo de estructura ('if', 'loop', 'general')
        
        Returns:
            Complejidad del caso promedio
        """
        
        # Caso 1: Si son iguales, el promedio es el mismo
        if peor == mejor:
            return peor
        
        # Caso 2: Diferencia solo en constantes (mismo grado y log_factor)
        if peor.grado == mejor.grado and peor.log_factor == mejor.log_factor:
            # El caso promedio es el mismo orden
            return peor
        
        # Caso 3: Diferencia en grados
        # Usamos análisis probabilístico estándar
        
        # Para condicionales (if-else): promedio ponderado
        if tipo_estructura == 'if':
            # Asumimos probabilidad 50/50 para if-else
            # Promedio = 0.5 * peor + 0.5 * mejor
            # En términos de Big-O, tomamos el dominante con factor reducido
            return AverageComplexityCalculator._promedio_ponderado(peor, mejor)
        
        # Para búsquedas/accesos: promedio aritmético en el exponente
        elif tipo_estructura == 'search':
            return AverageComplexityCalculator._promedio_geometrico(peor, mejor)
        
        # Caso general: promedio aritmético de grados
        else:
            return AverageComplexityCalculator._promedio_aritmetico(peor, mejor)
    
    @staticmethod
    def _promedio_aritmetico(peor: Complejidad, mejor: Complejidad) -> Complejidad:
        """
        Promedio aritmético: (peor + mejor) / 2
        En términos de complejidad, tomamos el grado promedio
        """
        grado_promedio = (peor.grado + mejor.grado) / 2
        log_promedio = (peor.log_factor + mejor.log_factor) / 2
        
        # Redondear hacia arriba (análisis conservador)
        import math
        return Complejidad(
            grado=math.ceil(grado_promedio),
            log_factor=math.ceil(log_promedio)
        )
    
    @staticmethod
    def _promedio_geometrico(peor: Complejidad, mejor: Complejidad) -> Complejidad:
        """
        Promedio geométrico: sqrt(peor * mejor)
        Útil para búsquedas y accesos
        """
        import math
        
        # Para grados
        if peor.grado > 0 and mejor.grado > 0:
            grado_geo = math.sqrt(peor.grado * mejor.grado)
        else:
            grado_geo = (peor.grado + mejor.grado) / 2
        
        # Para factores logarítmicos
        if peor.log_factor > 0 and mejor.log_factor > 0:
            log_geo = math.sqrt(peor.log_factor * mejor.log_factor)
        else:
            log_geo = (peor.log_factor + mejor.log_factor) / 2
        
        return Complejidad(
            grado=math.ceil(grado_geo),
            log_factor=math.ceil(log_geo)
        )
    
    @staticmethod
    def _promedio_ponderado(peor: Complejidad, mejor: Complejidad, 
                           peso_peor: float = 0.5) -> Complejidad:
        """
        Promedio ponderado según probabilidades
        Por defecto asume distribución uniforme (50/50)
        """
        # Si la diferencia es de más de 1 grado, tomamos el dominante
        if peor.grado - mejor.grado > 1:
            # El caso promedio tiende al peor caso en algoritmos reales
            return peor
        
        # Si están cerca, hacemos promedio real
        import math
        grado_ponderado = peso_peor * peor.grado + (1 - peso_peor) * mejor.grado
        log_ponderado = peso_peor * peor.log_factor + (1 - peso_peor) * mejor.log_factor
        
        return Complejidad(
            grado=math.ceil(grado_ponderado),
            log_factor=math.ceil(log_ponderado)
        )



# ============================================================================
# PARTE 4: GENERADOR DE REPORTES
# ============================================================================

class ReportGenerator:
    """Genera reportes detallados del análisis"""
    
    @staticmethod
    def generate_console_report(analysis: Dict, pseudocode: str) -> str:
        """Genera un reporte para mostrar en consola"""
        report = []
        report.append("=" * 80)
        report.append("ANÁLISIS DE COMPLEJIDAD COMPUTACIONAL")
        report.append("=" * 80)
        report.append("")
        
        # Pseudocódigo analizado
        report.append("PSEUDOCÓDIGO ANALIZADO:")
        report.append("-" * 80)
        for i, line in enumerate(pseudocode.split('\n'), 1):
            report.append(f"{i:3d} | {line}")
        report.append("-" * 80)
        report.append("")
        
        # Resultados principales
        report.append("RESULTADOS DEL ANÁLISIS:")
        report.append("-" * 80)
        report.append(f"  Peor Caso:     {analysis['peor_caso']}")
        report.append(f"  Mejor Caso:    {analysis['mejor_caso']}")
        report.append(f"  Caso Promedio: {analysis['caso_promedio']}")
        report.append("-" * 80)
        report.append("")
        
        # Análisis paso a paso
        report.append("ANÁLISIS DETALLADO PASO A PASO:")
        report.append("-" * 80)
        for step in analysis['pasos']:
            indent = "  " * step['profundidad']
            report.append(f"{indent}Línea {step['linea']}: {step['tipo']}")
            report.append(f"{indent}  Código: {step['codigo']}")
            report.append(f"{indent}  Complejidad: {step['complejidad']}")
            report.append(f"{indent}  Explicación: {step['explicacion']}")
            report.append("")
        report.append("-" * 80)
        
        return "\n".join(report)
    
    @staticmethod
    def export_to_file(analysis: Dict, pseudocode: str, filename: str):
        """Exporta el análisis a un archivo de texto"""
        report = ReportGenerator.generate_console_report(analysis, pseudocode)
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"✓ Reporte exportado a: {filename}")


# ============================================================================
# PARTE 5: FUNCIÓN PRINCIPAL Y CASOS DE PRUEBA
# ============================================================================

def analizar_algoritmo(pseudocodigo: str, mostrar_reporte: bool = True) -> Dict:
    """
    Función principal para analizar un algoritmo
    
    Args:
        pseudocodigo: Código en formato de pseudocódigo
        mostrar_reporte: Si se debe mostrar el reporte en consola
    
    Returns:
        Dict con el análisis completo
    """
    try:
        # 1. Parsear el código
        parser = Parser(pseudocodigo)
        ast = parser.parse()
        
        # 2. Analizar complejidad
        analyzer = ComplexityAnalyzer()
        analysis = analyzer.analyze(ast)
        
        # 3. Generar reporte
        if mostrar_reporte:
            report = ReportGenerator.generate_console_report(analysis, pseudocodigo)
            print(report)
        
        return analysis
        
    except Exception as e:
        print(f"Error al analizar el algoritmo: {e}")
        import traceback
        traceback.print_exc()
        return None


# ============================================================================
# CASOS DE PRUEBA
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("ANALIZADOR DE COMPLEJIDADES - SISTEMA DE PRUEBAS")
    print("="*80 + "\n")
    
    # Prueba 1: Algoritmo constante
    print("\n" + "█"*80)
    print("PRUEBA 1: Algoritmo con complejidad constante")
    print("█"*80)
    
    algo1 = """
begin
    x ← 10
    y ← 20
    z ← x + y
end
"""
    analizar_algoritmo(algo1)
    
    # Prueba 2: Algoritmo lineal
    print("\n" + "█"*80)
    print("PRUEBA 2: Algoritmo lineal (un ciclo)")
    print("█"*80)
    
    algo2 = """
begin
    suma ← 0
    for i ← 1 to n do
    begin
        suma ← suma + 1
    end
end
"""
    analizar_algoritmo(algo2)
    
    # Prueba 3: Algoritmo cuadrático
    print("\n" + "█"*80)
    print("PRUEBA 3: Algoritmo cuadrático (ciclos anidados)")
    print("█"*80)
    
    algo3 = """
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
    analizar_algoritmo(algo3)
    
    # Prueba 4: Algoritmo logarítmico
    print("\n" + "█"*80)
    print("PRUEBA 4: Algoritmo logarítmico (búsqueda binaria)")
    print("█"*80)
    
    algo4 = """
begin
    i ← 1
    while (i < n) do
    begin
        x ← x + 1
        i ← i * 2
    end
end
"""
    analizar_algoritmo(algo4)
    
    # Prueba 5: Condicional
    print("\n" + "█"*80)
    print("PRUEBA 5: Algoritmo con condicional (mejor y peor caso)")
    print("█"*80)
    
    algo5 = """
begin
    if (condicion) then
    begin
        for i ← 1 to n do
        begin
            x ← x + 1
        end
    end
    else
    begin
        y ← 10
    end
end
"""
    analizar_algoritmo(algo5)
    
    # Prueba 6: REPEAT-UNTIL
    print("\n" + "█"*80)
    print("PRUEBA 6: Ciclo REPEAT-UNTIL")
    print("█"*80)
    
    algo6 = """
begin
    i ← 1
    repeat
        x ← x + 1
        i ← i * 2
    until (i >= n)
end
"""
    analizar_algoritmo(algo6)
    
    # Prueba 7: Ciclos anidados mixtos
    print("\n" + "█"*80)
    print("PRUEBA 7: FOR con WHILE anidado")
    print("█"*80)
    
    algo7 = """
begin
    for i ← 1 to n do
    begin
        j ← 1
        while (j < n) do
        begin
            suma ← suma + 1
            j ← j * 2
        end
    end
end
"""
    analizar_algoritmo(algo7)
    
    # Prueba 8: Búsqueda en arreglo
    print("\n" + "█"*80)
    print("PRUEBA 8: Búsqueda lineal en arreglo")
    print("█"*80)
    
    algo8 = """
begin
    encontrado ← F
    for i ← 1 to length(A) do
    begin
        if (A[i] = valor) then
        begin
            encontrado ← T
        end
    end
end
"""
    analizar_algoritmo(algo8)
    
    # Prueba 9: Algoritmo cúbico
    print("\n" + "█"*80)
    print("PRUEBA 9: Algoritmo cúbico (3 ciclos anidados)")
    print("█"*80)
    
    algo9 = """
begin
    suma ← 0
    for i ← 1 to n do
    begin
        for j ← 1 to n do
        begin
            for k ← 1 to n do
            begin
                suma ← suma + 1
            end
        end
    end
end
"""
    analizar_algoritmo(algo9)
    
    # Prueba 10: Algoritmo con múltiples condicionales
    print("\n" + "█"*80)
    print("PRUEBA 10: Múltiples condicionales anidados")
    print("█"*80)
    
    algo10 = """
begin
    if (x > 0) then
    begin
        if (y > 0) then
        begin
            for i ← 1 to n do
            begin
                suma ← suma + 1
            end
        end
        else
        begin
            z ← 5
        end
    end
    else
    begin
        w ← 10
    end
end
"""
    analizar_algoritmo(algo10)
    
    print("\n" + "="*80)
    print("TODAS LAS PRUEBAS COMPLETADAS")
    print("="*80)