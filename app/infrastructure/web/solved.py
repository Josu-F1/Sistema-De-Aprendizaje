"""
Blueprint de Ejercicios Resueltos - LogicWeb UTA
Controlador Flask para mostrar las guías de estudio paso a paso: enunciados, pseudocódigo, diagramas y soluciones estáticas de C++.
"""

from flask import Blueprint, render_template, g, flash, redirect, url_for
from app.infrastructure.web.auth import login_required
from app.infrastructure.database.repositories import SqliteEjercicioRepository
from app.application.use_cases.exercise_use_cases import ObtenerEjercicioPorIdUseCase
from app.domain.exceptions import LogicWebException

solved_bp = Blueprint('solved', __name__, url_prefix='/solved')

@solved_bp.route('/<int:ejercicio_id>')
@login_required
def view_solved(ejercicio_id: int):
    """Muestra la explicación paso a paso de un ejercicio resuelto."""
    try:
        ejercicio_repo = SqliteEjercicioRepository()
        use_case = ObtenerEjercicioPorIdUseCase(ejercicio_repo)
        ejercicio = use_case.ejecutar(ejercicio_id)
    except LogicWebException as e:
        flash(e.message, "danger")
        return redirect(url_for('theory.learning_path'))

    # Datos adicionales didácticos estructurados para la explicación del ejercicio
    guia_didactica = {}
    
    if ejercicio_id == 1:
        guia_didactica = {
            "caso_real": "En una planta embotelladora automatizada, se requiere calcular el número total de combinaciones de lotes para empacar productos en cajas de diferentes tamaños. La fórmula de combinaciones requiere el uso intensivo de factoriales. Si el algoritmo calcula incorrectamente el factorial por desbordamiento de memoria, la planta programará camiones con cantidades erróneas, provocando pérdidas de miles de dólares.",
            "analisis_logico": [
                "Para calcular N!, multiplicamos 1 * 2 * 3 * ... * N.",
                "Usamos una variable acumuladora inicializada en 1.",
                "Estructura repetitiva: Un ciclo `for` desde 1 hasta N es ideal para este fin.",
                "Control de límites: Si N es mayor a 12, el resultado supera 2,147,483,647 (el valor máximo de un entero de 32 bits firmado en C++). C++ no lanzará un error automáticamente, sino que desbordará el acumulador dando un número negativo. ¡Por eso debemos validar o usar tipos más grandes como `long long`!"
            ],
            "explicacion_cpp": [
                {"linea": "int n;", "explicacion": "Declara una variable entera de 32 bits con signo para almacenar la entrada del usuario."},
                {"linea": "cin >> n;", "explicacion": "Lee el valor ingresado por teclado (flujo de entrada estándar)."},
                {"linea": "int fact = 1;", "explicacion": "Inicializa el acumulador multiplicativo en 1. Si fuera 0, toda multiplicación daría 0."},
                {"linea": "for (int i = 1; i <= n; i++)", "explicacion": "Ciclo controlado por contador. 'i' incrementa de 1 en 1 hasta alcanzar 'n'."},
                {"linea": "fact *= i;", "explicacion": "Operador de asignación compuesta equivalente a: `fact = fact * i`."}
            ]
        }
    elif ejercicio_id == 2:
        guia_didactica = {
            "caso_real": "Los sistemas de reservas de aerolíneas operan vuelos que cruzan zonas horarias. Si un algoritmo calcula de forma errónea si el año de vuelo es bisiesto, las fechas de los boletos del 29 de febrero se desfasarán, cancelando reservas automáticas y dejando varados a cientos de pasajeros en aeropuertos internacionales.",
            "analisis_logico": [
                "Un año es bisiesto si cumple con las siguientes reglas astronómicas:",
                "1. Debe ser divisible exactamente por 4 (ej. 2024).",
                "2. NO debe ser divisible por 100 (ej. 1900 no es bisiesto, a pesar de ser divisible por 4).",
                "3. A MENOS que también sea divisible por 400 (ej. 2000 sí es bisiesto, ya que cumple esta excepción especial).",
                "En C++, combinamos estas reglas usando los operadores lógicos AND (`&&`) y OR (`||`), junto con el operador módulo `%` para verificar divisibilidad."
            ],
            "explicacion_cpp": [
                {"linea": "year % 4 == 0", "explicacion": "Verifica si el residuo de dividir el año entre 4 es igual a cero (divisibilidad por 4)."},
                {"linea": "year % 100 != 0", "explicacion": "Verifica que el año NO sea divisible de forma exacta por 100."},
                {"linea": "year % 400 == 0", "explicacion": "Verifica si el año es divisible exactamente por 400 (excepción para años de fin de siglo)."},
                {"linea": "if ((year % 4 == 0 && year % 100 != 0) || (year % 400 == 0))", "explicacion": "Une todas las condiciones en una sola expresión booleana evaluada de izquierda a derecha."}
            ]
        }
    elif ejercicio_id == 3:
        guia_didactica = {
            "caso_real": "En la criptografía moderna que protege las transferencias bancarias y las contraseñas en internet (algoritmo RSA), se requiere la generación de dos números primos gigantescos. Si el algoritmo de verificación de primos falla por un error lógico, la clave criptográfica será vulnerable, permitiendo que piratas informáticos roben información confidencial de las cuentas de los usuarios.",
            "analisis_logico": [
                "Un número primo es divisible únicamente por 1 y por sí mismo.",
                "Lógica directa: Dividir N entre todos los números del 2 al N-1. Si algún residuo es 0, no es primo. Complejidad: O(N).",
                "Lógica optimizada (C++ Eficiente): Si N es compuesto, tiene un factor menor o igual a su raíz cuadrada (√N). Por ende, es suficiente dividir hasta √N (es decir, `i * i <= N`). Complejidad: O(√N). ¡Esto hace que el programa sea miles de veces más rápido!"
            ],
            "explicacion_cpp": [
                {"linea": "if (n <= 1)", "explicacion": "Los números menores o iguales a 1 (como 0, 1 o negativos) no se consideran primos por definición matemática."},
                {"linea": "for (int i = 2; i * i <= n; i++)", "explicacion": "Optimización crucial. Al condicionar `i * i <= n`, el ciclo se detiene exactamente en la raíz cuadrada de 'n'. Evita iteraciones innecesarias."},
                {"linea": "if (n % i == 0)", "explicacion": "Si el número 'n' es divisible para 'i' (residuo cero), significa que tiene otro divisor, por lo que NO es primo."},
                {"linea": "break;", "explicacion": "Instrucción de escape inmediato del ciclo. Si ya encontramos un divisor, no hace falta seguir buscando."}
            ]
        }
    elif ejercicio_id == 4:
        guia_didactica = {
            "caso_real": "Los sistemas de radar y piloto automático de vehículos autónomos capturan lecturas de distancia de múltiples sensores ultrasónicos simultáneamente. Para tomar decisiones de frenado de emergencia, la computadora a bordo debe ordenar instantáneamente las distancias de los obstáculos más cercanos. Si el algoritmo de ordenamiento falla, el vehículo calculará mal la distancia al obstáculo más crítico, provocando una colisión.",
            "analisis_logico": [
                "Recibimos 3 números enteros desordenados.",
                "En programación estructurada, podemos ordenarlos mediante intercambios sucesivos utilizando una variable temporal (`swap`), o comparando permutaciones.",
                "En C++, podemos usar la función estándar `std::sort()` de la librería `<algorithm>`, que implementa de forma óptima un algoritmo híbrido (Introsort) de alto rendimiento."
            ],
            "explicacion_cpp": [
                {"linea": "#include <algorithm>", "explicacion": "Directiva que importa funciones de ordenación y búsqueda optimizadas de C++ estándar."},
                {"linea": "int arr[3] = {a, b, c};", "explicacion": "Declara y define un vector/arreglo estático de 3 posiciones indexadas de 0 a 2 en C++."},
                {"linea": "sort(arr, arr + 3);", "explicacion": "Ordena el arreglo `arr` desde la primera posición hasta la última (arr + 3) de manera ascendente."}
            ]
        }

    return render_template(
        'solved/solved.html',
        ejercicio=ejercicio,
        guia=guia_didactica
    )
