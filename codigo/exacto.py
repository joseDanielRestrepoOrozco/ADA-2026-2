"""Algoritmos exactos de la Parte 1 (sección 2.3.1 del enunciado).

- `fuerza_bruta` revisa las |C| configuraciones. Es lenta pero obviamente
  correcta, así que sirve de referencia para comprobar todo lo demás.
- `backtracking` es el Algoritmo 2.3.1: recorre el árbol de decisiones y
  poda con la cota UB = |{i : R_i ⊆ P ∪ U_{>j}}|.
"""

import instancias
from modelo import contar_resueltas


def fuerza_bruta(problema):
    """Evalúa todas las configuraciones y se queda con la mejor."""
    mejor_config, mejor_valor = None, -1
    for config in problema.configuraciones():
        valor = problema.resueltas(config)
        if valor > mejor_valor:
            mejor_config, mejor_valor = config, valor
    return mejor_config, mejor_valor


def uniones_restantes(problema):
    """resto[j] = unión de los S_o de todas las opciones de las categorías j..m-1.

    Se calcula una sola vez de atrás hacia adelante. resto[m] = 0 porque en
    una hoja ya no queda nada por elegir, y así la cota de una hoja es su
    valor exacto.
    """
    resto = [0] * (problema.m + 1)
    for j in range(problema.m - 1, -1, -1):
        todas = 0
        for reglas in problema.cobertura[j]:
            todas |= reglas
        resto[j] = resto[j + 1] | todas
    return resto


def backtracking(problema, ordenar=False, regla=None):
    """Algoritmo 2.3.1. Devuelve (config, resueltas, nodos).

    `nodos` cuenta la raíz más cada nodo al que se le calculó la cota
    (internos y hojas), incluidos los que se podaron justo después. Sin
    poda llega a `nodos_maximos(problema)`. La cota de la raíz no hace
    falta calcularla: nunca poda porque el mejor arranca en -1.

    Con ordenar=True los hijos de cada nodo se visitan de mayor a menor cota.
    La idea es encontrar pronto una configuración buena para que la poda
    corte más; el resultado es el mismo, solo cambia cuántos nodos se tocan.
    """
    resto = uniones_restantes(problema)
    mejor_valor, mejor_config = -1, None  # -1 para que la primera hoja siempre gane
    nodos = 0  # cada corrida suma su raíz: su cota es >= 0 > -1, nunca se poda
    elegidas = []
    primeras = range(problema.k[0])  # opciones de la primera categoría que se pueden expandir

    def explorar(cubiertas, j):
        nonlocal mejor_valor, mejor_config, nodos
        # Cota de cada hijo: lo que ya cubrimos más lo que podrían aportar,
        # todas juntas, las categorías que siguen.
        hijos = []
        for opcion, reglas in enumerate(problema.cobertura[j]):
            if j == 0 and opcion not in primeras:
                continue
            cota = contar_resueltas(problema.exigencias, cubiertas | reglas | resto[j + 1])
            hijos.append((cota, opcion, reglas))
        nodos += len(hijos)
        if ordenar or regla == 2:
            # sort es estable: a igual cota se respeta el orden de las opciones.
            hijos.sort(key=lambda hijo: hijo[0], reverse=True)
        if regla == 2:
            hijos = hijos[:2]

        for cota, opcion, reglas in hijos:
            # Se compara contra el mejor de *ahora*: un hermano anterior pudo
            # haberlo subido al recorrer su subárbol.
            if cota <= mejor_valor:
                continue
            elegidas.append(opcion)
            if j + 1 == problema.m:
                # En una hoja la cota es exacta (resto[m] = 0).
                mejor_valor, mejor_config = cota, tuple(elegidas)
            else:
                explorar(cubiertas | reglas, j + 1)
            elegidas.pop()

    if regla == 3:
        print('entre a regka 3')
        mitad = problema.k[0] // 2
        resultados = []
        
        for primeras in (range(mitad), range(mitad, problema.k[0])):
            mejor_valor, mejor_config = -1, None
            nodos += 1
            
            explorar(0, 0)
            resultados.append((mejor_valor, mejor_config))

        mejor_valor, mejor_config = max(resultados, key=lambda r: r[0])
    else:
        nodos += 1
        explorar(0, 0)

    if regla == 1:
        print('entre a regla 1')
        mejor_config = list(mejor_config)
        mejoro = True
        while mejoro:
            mejoro = False
            
            for j in range(problema.m):
                for opcion in range(problema.k[j]):
                    
                    vecina = mejor_config[:j] + [opcion] + mejor_config[j + 1:]
                    valor = problema.resueltas(vecina)
                    
                    if valor > mejor_valor:
                        mejor_config, mejor_valor, mejoro = vecina, valor, True
        mejor_config = tuple(mejor_config)
        
    return mejor_config, mejor_valor, nodos


def nodos_maximos(problema):
    """Tamaño del árbol completo: 1 + k_1 + k_1 k_2 + ... + k_1 ... k_m.

    Es lo que visita el backtracking cuando la poda no corta nada.
    """
    total, nivel = 1, 1
    for kj in problema.k:
        nivel *= kj
        total += nivel
    return total


if __name__ == "__main__":
    print("semilla regla config precision nodos optimo")
    for semilla in range(50):
        problema = instancias.con_temperatura(instancias.base(semilla), semilla)
        _, optimo = fuerza_bruta(problema)
        for regla in (None, 1, 2, 3):
            config, valor, nodos = backtracking(problema, regla=regla)
            print(semilla, regla or "-", config, f"{valor / problema.n:.4f}", nodos,
                  "si" if valor == optimo else "no")
