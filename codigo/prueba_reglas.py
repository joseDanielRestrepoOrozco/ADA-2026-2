import instancias
from exacto import backtracking, fuerza_bruta

problema = instancias.con_temperatura(instancias.base(0), 0)
config_optima, optimo = fuerza_bruta(problema)


print(f"Instancia base con temperatura: {problema.tam_espacio()}configuraciones, {problema.n} instancias")

print(f"Óptimo (fuerza bruta): {config_optima}  precisión {optimo / problema.n:4f}")
print()


for regla in (None, 1, 2, 3):
    config, valor, nodos = backtracking(problema, regla=regla)
    estado = "óptimo" if valor == optimo else "NO óptimo"
    
    print(f"regla {regla or '-'}: {config}  precisión {valor / problema.n:.4f}  nodos {nodos}  {estado}")
