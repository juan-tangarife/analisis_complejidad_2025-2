"""
Generador de visualizaciones para AST y diagramas de flujo
Usa el parser existente de main.py
"""

from typing import Optional
from main import Parser, ASTNode, ProgramNode, ForLoopNode, WhileLoopNode, RepeatLoopNode, IfNode, AssignmentNode, ProcedureCallNode


class ASTVisualizer:
    """
    Genera visualizaciones del AST usando Graphviz
    """
    
    def __init__(self):
        self.node_counter = 0
        self.dot_lines = []
    
    def generar_diagrama_ast(self, pseudocodigo: str) -> Optional[str]:
        """
        Genera un diagrama AST usando Graphviz
        
        Args:
            pseudocodigo: El código a visualizar
            
        Returns:
            String con código DOT de Graphviz
        """
        try:
            # Parsear el código
            parser = Parser(pseudocodigo)
            ast = parser.parse()
            
            # Inicializar
            self.node_counter = 0
            self.dot_lines = []
            
            # Header del grafo
            self.dot_lines.append('digraph AST {')
            self.dot_lines.append('    rankdir=TB;')
            self.dot_lines.append('    node [shape=box, style=filled, fontname="Arial"];')
            self.dot_lines.append('    edge [fontname="Arial", fontsize=10];')
            self.dot_lines.append('')
            
            # Generar nodos
            root_id = self._generar_nodo_ast(ast)
            
            # Footer
            self.dot_lines.append('}')
            
            return '\n'.join(self.dot_lines)
            
        except Exception as e:
            print(f"❌ Error al generar AST: {e}")
            return None
    
    def _generar_nodo_ast(self, node: ASTNode, parent_id: Optional[int] = None) -> int:
        """Genera recursivamente los nodos del AST"""
        current_id = self.node_counter
        self.node_counter += 1
        
        # Determinar tipo y contenido
        if isinstance(node, ProgramNode):
            label = "PROGRAM"
            color = "#4CAF50"
            
            self.dot_lines.append(f'    N{current_id} [label="{label}", fillcolor="{color}", fontcolor="white"];')
            
            # Procesar hijos
            for i, stmt in enumerate(node.statements):
                child_id = self._generar_nodo_ast(stmt, current_id)
                self.dot_lines.append(f'    N{current_id} -> N{child_id} [label="stmt{i+1}"];')
        
        elif isinstance(node, ForLoopNode):
            label = f"FOR\\n{node.variable} ← {node.start} to {node.limit}"
            color = "#2196F3"
            
            self.dot_lines.append(f'    N{current_id} [label="{label}", fillcolor="{color}", fontcolor="white"];')
            
            # Cuerpo del loop
            for i, stmt in enumerate(node.body):
                child_id = self._generar_nodo_ast(stmt, current_id)
                self.dot_lines.append(f'    N{current_id} -> N{child_id} [label="body{i+1}"];')
        
        elif isinstance(node, WhileLoopNode):
            label = f"WHILE\\n({node.condition})"
            color = "#2196F3"
            
            self.dot_lines.append(f'    N{current_id} [label="{label}", fillcolor="{color}", fontcolor="white"];')
            
            for i, stmt in enumerate(node.body):
                child_id = self._generar_nodo_ast(stmt, current_id)
                self.dot_lines.append(f'    N{current_id} -> N{child_id} [label="body{i+1}"];')
        
        elif isinstance(node, RepeatLoopNode):
            label = f"REPEAT\\nuntil ({node.condition})"
            color = "#2196F3"
            
            self.dot_lines.append(f'    N{current_id} [label="{label}", fillcolor="{color}", fontcolor="white"];')
            
            for i, stmt in enumerate(node.body):
                child_id = self._generar_nodo_ast(stmt, current_id)
                self.dot_lines.append(f'    N{current_id} -> N{child_id} [label="body{i+1}"];')
        
        elif isinstance(node, IfNode):
            label = f"IF\\n({node.condition})"
            color = "#FF9800"
            
            self.dot_lines.append(f'    N{current_id} [label="{label}", fillcolor="{color}", fontcolor="white"];')
            
            # Rama THEN
            if node.if_body:
                for i, stmt in enumerate(node.if_body):
                    child_id = self._generar_nodo_ast(stmt, current_id)
                    self.dot_lines.append(f'    N{current_id} -> N{child_id} [label="then", color="green"];')
            
            # Rama ELSE
            if node.else_body:
                for i, stmt in enumerate(node.else_body):
                    child_id = self._generar_nodo_ast(stmt, current_id)
                    self.dot_lines.append(f'    N{current_id} -> N{child_id} [label="else", color="red"];')
        
        elif isinstance(node, AssignmentNode):
            # Escapar caracteres especiales
            code = node.text.replace('"', '\\"').replace('←', '<-')
            label = f"ASSIGN\\n{code}"
            color = "#9C27B0"
            
            self.dot_lines.append(f'    N{current_id} [label="{label}", fillcolor="{color}", fontcolor="white"];')
        
        elif isinstance(node, ProcedureCallNode):
            label = f"CALL\\n{node.name}()"
            color = "#F44336"
            
            self.dot_lines.append(f'    N{current_id} [label="{label}", fillcolor="{color}", fontcolor="white"];')
        
        else:
            label = f"{node.__class__.__name__}"
            color = "#607D8B"
            
            self.dot_lines.append(f'    N{current_id} [label="{label}", fillcolor="{color}", fontcolor="white"];')
        
        return current_id
    
    def generar_diagrama_flujo(self, pseudocodigo: str) -> Optional[str]:
        """
        Genera un diagrama de flujo usando Graphviz
        Simplificado para mostrar el flujo de ejecución
        """
        try:
            parser = Parser(pseudocodigo)
            ast = parser.parse()
            
            self.node_counter = 0
            self.dot_lines = []
            
            # Header
            self.dot_lines.append('digraph Flujo {')
            self.dot_lines.append('    rankdir=TB;')
            self.dot_lines.append('    node [fontname="Arial"];')
            self.dot_lines.append('    edge [fontname="Arial"];')
            self.dot_lines.append('')
            
            # Nodo inicial
            start_id = self.node_counter
            self.node_counter += 1
            self.dot_lines.append(f'    N{start_id} [label="Inicio", shape=ellipse, style=filled, fillcolor="#4CAF50", fontcolor="white"];')
            
            # Generar flujo
            last_id = self._generar_flujo(ast, start_id)
            
            # Nodo final
            end_id = self.node_counter
            self.node_counter += 1
            self.dot_lines.append(f'    N{end_id} [label="Fin", shape=ellipse, style=filled, fillcolor="#F44336", fontcolor="white"];')
            self.dot_lines.append(f'    N{last_id} -> N{end_id};')
            
            self.dot_lines.append('}')
            
            return '\n'.join(self.dot_lines)
            
        except Exception as e:
            print(f"❌ Error al generar diagrama de flujo: {e}")
            return None
    
    def _generar_flujo(self, node: ASTNode, prev_id: int) -> int:
        """Genera el flujo de ejecución"""
        
        if isinstance(node, ProgramNode):
            current_id = prev_id
            for stmt in node.statements:
                current_id = self._generar_flujo(stmt, current_id)
            return current_id
        
        elif isinstance(node, AssignmentNode):
            current_id = self.node_counter
            self.node_counter += 1
            
            label = node.text.replace('←', '<-').replace('"', '\\"')
            self.dot_lines.append(f'    N{current_id} [label="{label}", shape=box, style=filled, fillcolor="#E3F2FD"];')
            self.dot_lines.append(f'    N{prev_id} -> N{current_id};')
            
            return current_id
        
        elif isinstance(node, ForLoopNode):
            # Nodo de decisión del loop
            loop_id = self.node_counter
            self.node_counter += 1
            
            label = f"{node.variable} ← {node.start} to {node.limit}"
            self.dot_lines.append(f'    N{loop_id} [label="{label}", shape=diamond, style=filled, fillcolor="#FFF9C4"];')
            self.dot_lines.append(f'    N{prev_id} -> N{loop_id};')
            
            # Cuerpo del loop
            body_start = loop_id
            for stmt in node.body:
                body_start = self._generar_flujo(stmt, body_start)
            
            # Regresar al loop
            self.dot_lines.append(f'    N{body_start} -> N{loop_id} [label="repetir"];')
            
            return loop_id
        
        elif isinstance(node, IfNode):
            # Nodo de decisión
            if_id = self.node_counter
            self.node_counter += 1
            
            label = node.condition.replace('"', '\\"')
            self.dot_lines.append(f'    N{if_id} [label="{label}", shape=diamond, style=filled, fillcolor="#FFE0B2"];')
            self.dot_lines.append(f'    N{prev_id} -> N{if_id};')
            
            # Rama TRUE
            then_start = if_id
            for stmt in node.if_body:
                then_start = self._generar_flujo(stmt, then_start)
            
            # Rama FALSE
            else_start = if_id
            if node.else_body:
                for stmt in node.else_body:
                    else_start = self._generar_flujo(stmt, else_start)
            
            # Nodo de convergencia
            merge_id = self.node_counter
            self.node_counter += 1
            self.dot_lines.append(f'    N{merge_id} [label="", shape=point, width=0.1];')
            
            self.dot_lines.append(f'    N{then_start} -> N{merge_id};')
            if node.else_body:
                self.dot_lines.append(f'    N{else_start} -> N{merge_id};')
            else:
                self.dot_lines.append(f'    N{if_id} -> N{merge_id} [label="no"];')
            
            return merge_id
        
        else:
            return prev_id