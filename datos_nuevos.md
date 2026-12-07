# Probar el proyecto con datos nuevos

Los cuadernos ya leen `datos_visibles.json` desde la raíz. Para usar otro archivo basta con guardarlo con ese nombre y apartar los cachés de la corrida anterior. No hay que editar `codigo/`, `oraculo.py`, `ayudas.py` ni los cuadernos.

Con prompts reales hace falta Colab (u otra máquina) con GPU CUDA. `cargar_modelo` se detiene si no hay GPU. Los experimentos de `codigo/experimentos_parte1.py` y `codigo/experimentos_parte2.py` no leen ese JSON: fabrican sus propias instancias y siguen corriendo en CPU.

## Qué se puede probar

| Qué quiere medir | Dónde | Qué hace con el archivo |
|---|---|---|
| La configuración de `entrega.json` sobre todas las instancias | `notebooks/02_evaluacion_entrega.ipynb` | Evalúa cada instancia, sin usar `split` |
| Una búsqueda nueva por coordenadas, con temperatura 0.3 y 0.7 y un segundo arranque | `notebooks/01_busqueda_y_resultados.ipynb`, secciones 1 a 3 | Usa solo las instancias con `split` `busqueda` y `validacion` |

La búsqueda parte de las cuatro configuraciones que ya están en `codigo/busqueda_real.py` y se mueve de a una ranura, con tope de 12 000 consultas nuevas y 3 pasadas. Esas configuraciones siguen siendo válidas: son índices del catálogo del curso.

Backtracking, eliminación sucesiva, reparto uniforme, UCB1, recocido simulado y algoritmo genético no tienen una entrada para este JSON. Están escritos sobre el modelo sintético de `codigo/instancias.py`.

## Forma del archivo

Lista JSON. Cada elemento que vaya a evaluarse necesita:

| Campo | Uso |
|---|---|
| `id` | Entra en la clave del caché. Si coincide con un `id` viejo, el caché devuelve la respuesta vieja. |
| `prompt` | Texto de la solicitud. |
| `ids` | Familias del verificador, en orden. |
| `kwargs` | Un diccionario por cada elemento de `ids`. |
| `restriccion` | Texto de las restricciones, separadas por tabulador. Puede ir vacío. |
| `split` | Solo lo usa la búsqueda. Valores que entran: `busqueda` y `validacion`. `descartada` no se mide. |

`pregunta` y `familia` pueden venir; el oráculo no los lee.

Antes de sustituir el archivo del curso, compruebe el nuevo en la raíz del proyecto:

```bash
python3 -c "
import json
from collections import Counter
d = json.load(open('datos_nuevos.json'))
print(len(d), 'instancias')
print('claves', sorted(d[0]))
print(Counter(x.get('split') for x in d))
obligatorios = ('id', 'prompt', 'ids', 'kwargs', 'restriccion')
print('faltan', [k for k in obligatorios if k not in d[0]] or 'ninguna')
"
```

Para el cuaderno 02 basta con que existan los cinco campos obligatorios. Para el cuaderno 01 tiene que haber al menos una instancia `busqueda` y una `validacion`. Con alguna de las dos listas vacía, `evaluar` divide por cero.

Las familias de `ids` tienen que estar en el verificador de IFEvalG que instala `codigo/preparar_colab.sh`. Si una familia no está, la corrida se detiene con `KeyError`.

## Apartar la corrida anterior

Hágalo en la raíz, antes de abrir los cuadernos. Así se conserva la evidencia ya entregada y el caché no mezcla archivos.

```bash
mv datos_visibles.json datos_visibles.original.json
cp datos_nuevos.json datos_visibles.json

mkdir -p evidencias/real/apartado
mv evidencias/real/cache_oraculo.json evidencias/real/apartado/ 2>/dev/null || true
mv evidencias/real/cache_evaluacion.json evidencias/real/apartado/ 2>/dev/null || true
```

El caché reconoce una instancia solo por `id`, modelo, configuración y semilla. Dos archivos distintos con el mismo `id` comparten respuesta si comparten caché. Con el archivo nuevo llamado `datos_visibles.json`, los cuadernos vuelven a usar `cache_oraculo.json` y `cache_evaluacion.json`: por eso hay que moverlos, no dejarlos en su sitio.

Para volver al archivo del curso:

```bash
mv datos_visibles.json datos_nuevos.json
mv datos_visibles.original.json datos_visibles.json
```

Los cachés nuevos que se hayan creado pueden quedarse, o moverse a `evidencias/real/apartado/` si quiere recuperar los originales.

## Entorno

1. Suba la carpeta del proyecto a Colab. Si va comprimida: súbala al panel Archivos y, en una celda, `!unzip -q entrega.zip -d /content/proyecto`. Tiene que existir `/content/proyecto/codigo/`.
2. *Entorno de ejecución ▸ Cambiar tipo de entorno de ejecución ▸ GPU*. Sin ese paso, la carga del modelo se detiene.
3. Abra el cuaderno desde esa carpeta. La primera celda de código instala las librerías y clona los verificadores en `/content/open-instruct`.

En una T4, un lote de 96 prompts puede quedarse sin memoria. El oráculo reintenta de a un prompt y la corrida sigue, más lenta. La búsqueda anterior, con 100 instancias de búsqueda, gastó del orden de una hora en una A100. Con más instancias de búsqueda, cada candidata cuesta más consultas y el tope de 12 000 corta antes la búsqueda.

## Calificar la configuración ya entregada

Cuaderno `notebooks/02_evaluacion_entrega.ipynb`.

1. GPU activada y archivo ya sustituido, con `cache_evaluacion.json` apartado.
2. *Ejecutar todo*.

El cuaderno lee `entrega.json` y mide esa configuración sobre todas las instancias del archivo. No llama a `dividir`. El resultado queda en `evidencias/real/evaluacion_entrega.json` y las respuestas del modelo en `evidencias/real/cache_evaluacion.json`.

La primera celda ya trae `DATOS = "datos_visibles.json"`. Con el archivo sustituido bajo ese nombre, déjela igual. Si más adelante le pasan otro archivo y quiere conservarlo con otro nombre, cambie solo esa variable: el cuaderno crea un caché y un resultado con el nombre del archivo, y no reutiliza el de `datos_visibles.json`.

## Buscar de nuevo por coordenadas

Cuaderno `notebooks/01_busqueda_y_resultados.ipynb`. Ejecute solo las secciones 1, 2 y 3.

1. Sección 1, preparación del entorno.
2. Sección 2, modelo y oráculo. Tiene que imprimir las instancias del archivo nuevo y `caché: 0 respuestas recuperadas` la primera vez. Si imprime miles de respuestas recuperadas, el caché viejo sigue en `evidencias/real/cache_oraculo.json`.
3. Sección 3, las dos celdas de código, en este orden: primero `campana`, después `segundo_arranque`.

`campana` mide las cuatro configuraciones de partida sobre búsqueda, recorre las coordenadas desde `rol=4, estrategia=2, formato=0, estilo=7, cierre=3`, valida la elegida y la de partida, y prueba la elegida con temperatura 0.3 y 0.7. `segundo_arranque` repite las coordenadas desde la mejor de las otras tres. Cada línea impresa es una evaluación: aciertos, consultas nuevas y la configuración.

Esos resultados quedan en `evidencias/real/repeticion/`:

| Archivo | Contenido |
|---|---|
| `resumen.json` | Configuración elegida, aciertos de búsqueda y de validación, temperaturas, consultas |
| `resumen_segundo_arranque.json` | Segunda búsqueda |
| `consultas.jsonl` | Una línea por evaluación de `campana` |
| `consultas_segundo_arranque.jsonl` | Una línea por evaluación del segundo arranque |
| `../cache_oraculo.json` | Respuestas completas del modelo |

Deténgase ahí. Las secciones 4 a 8 comparan contra `evidencias/real/consultas.jsonl` de la corrida ya entregada. La sección 8 además reescribe `entrega.json`. Con datos nuevos esa comparación no corresponde y *Ejecutar todo* la lanza igual.

La configuración ganadora está en `elegida` dentro de `evidencias/real/repeticion/resumen.json`. El cuaderno no la copia a `entrega.json` si usted no ejecuta la sección 8.

## Lista de comprobación

- [ ] El archivo nuevo tiene `id`, `prompt`, `ids`, `kwargs` y `restriccion`.
- [ ] Para buscar: hay instancias `busqueda` y `validacion`.
- [ ] `datos_visibles.original.json` guarda el archivo del curso.
- [ ] `cache_oraculo.json` y `cache_evaluacion.json` están en `evidencias/real/apartado/`, no en `evidencias/real/`.
- [ ] El entorno de Colab es GPU.
- [ ] La primera carga del modelo imprime `caché: 0 respuestas recuperadas`.
- [ ] El cuaderno 01 se detuvo al terminar `segundo_arranque`.
