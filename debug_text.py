from recursion_analyzer import analizar_algoritmo_recursivo

codigo = """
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

print("Probando factorial...")
analizar_algoritmo_recursivo(codigo, "factorial")