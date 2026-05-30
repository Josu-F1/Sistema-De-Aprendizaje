"""
Blueprint de Contenidos Teóricos - LogicWeb UTA
Controlador Flask para mostrar el mapa de conceptos (Skill Tree) y los contenidos académicos de la asignatura.
"""

from flask import Blueprint, render_template, g, redirect, url_for
from app.infrastructure.web.auth import login_required
from app.infrastructure.database.repositories import SqliteEjercicioRepository, SqliteIntentoRepository
from app.application.use_cases.report_use_cases import ObtenerEstadisticasUsuarioUseCase

theory_bp = Blueprint('theory', __name__, url_prefix='/theory')

@theory_bp.route('/path')
@login_required
def learning_path():
    """
    Renderiza el Mapa de Aprendizaje (Skill Tree) estilo Exercism.
    Calcula el progreso del usuario para activar visualmente los nodos desbloqueados.
    """
    ejercicio_repo = SqliteEjercicioRepository()
    intento_repo = SqliteIntentoRepository()
    
    stats_use_case = ObtenerEstadisticasUsuarioUseCase(intento_repo, ejercicio_repo)
    estadisticas = stats_use_case.ejecutar(g.usuario.id)
    
    # Lista de todos los ejercicios del sistema para mapear en el árbol
    ejercicios = ejercicio_repo.obtener_todos()
    
    # Agrupar ejercicios por unidad para el mapa
    unidad_1_ejercicios = [e for e in ejercicios if e.unidad_id == 1]
    unidad_2_ejercicios = [e for e in ejercicios if e.unidad_id == 2]

    # Datos estructurados para dibujar la ruta educativa en el frontend
    mapa_ruta = {
        "unidades": [
            {
                "id": 1,
                "titulo": "Unidad 1: Estructuras Condicionales y Lógica Básica",
                "descripcion": "Aprende las bases de la toma de decisiones algorítmicas en C++.",
                "ejercicios": unidad_1_ejercicios,
                "completados": estadisticas["progreso_unidades"][1]["completados"],
                "total": estadisticas["progreso_unidades"][1]["total"]
            },
            {
                "id": 2,
                "titulo": "Unidad 2: Bucles, Iteración y Eficiencia Algorítmica",
                "descripcion": "Domina los ciclos repetitivos y optimiza el rendimiento del código.",
                "ejercicios": unidad_2_ejercicios,
                "completados": estadisticas["progreso_unidades"][2]["completados"],
                "total": estadisticas["progreso_unidades"][2]["total"]
            }
        ],
        "progreso_general": estadisticas["progreso_porcentaje"],
        "ejercicios_resueltos": list(estadisticas["progreso_unidades"]) # Lista de IDs resueltos
    }

    # Obtener el conjunto de IDs de ejercicios aprobados (AC) para marcarlos como completados
    intentos = intento_repo.obtener_por_usuario(g.usuario.id)
    ejercicios_completados = {i.ejercicio_id for i in intentos if i.estado_oj == "AC"}

    return render_template(
        'theory/path.html',
        mapa=mapa_ruta,
        ejercicios_completados=ejercicios_completados
    )


@theory_bp.route('/unit/<int:unit_id>')
@login_required
def unit_details(unit_id: int):
    """Muestra la teoría académica de la unidad seleccionada."""
    ejercicio_repo = SqliteEjercicioRepository()
    ejercicios = [e for e in ejercicio_repo.obtener_todos() if e.unidad_id == unit_id]
    
    if unit_id == 1:
        titulo = "Unidad 1: Fundamentos de Lógica y Estructuras Condicionales"
        teoria = {
            "introduccion": "Las estructuras condicionales permiten alterar el flujo secuencial de un programa basándose en el cumplimiento de una condición lógica.",
            "secciones": [
                {
                    "subtitulo": "1. Variables y Tipos de Datos en C++",
                    "contenido": "En C++, toda variable debe ser declarada con un tipo específico (ej. `int` para enteros de 32 bits, `float` para decimales). La declaración de tipos garantiza que el compilador reserve la cantidad exacta de memoria necesaria."
                },
                {
                    "subtitulo": "2. Condicionales Simples y Anidados (`if` / `else`)",
                    "contenido": "La instrucción `if` evalúa una expresión booleana. Si es verdadera, se ejecuta su bloque de código asociado; de lo contrario, puede saltar a un bloque `else`. Los condicionales anidados permiten evaluar múltiples variables en cascada."
                },
                {
                    "subtitulo": "3. Cuidado con los Límites Físicos",
                    "contenido": "Los tipos numéricos en C++ tienen límites fijos. Un `int` estándar con signo almacena valores entre -2,147,483,648 y 2,147,483,647. Cuando superamos estos límites, ocurre un 'overflow' o desbordamiento, generando resultados erráticos. ¡Este es uno de los bugs más comunes en el software real!"
                }
            ]
        }
    elif unit_id == 2:
        titulo = "Unidad 2: Ciclos Repetitivos y Complejidad Lógica"
        teoria = {
            "introduccion": "Los bucles permiten repetir un conjunto de instrucciones un número determinado de veces o mientras se cumpla una condición lógica.",
            "secciones": [
                {
                    "subtitulo": "1. El Ciclo 'while' vs 'for' en C++",
                    "contenido": "El bucle `for` se prefiere cuando conocemos de antemano el número de iteraciones (ej. recorrer un arreglo). El bucle `while` es ideal cuando la parada depende de una condición dinámica externa."
                },
                {
                    "subtitulo": "2. Evitando el Bucle Infinito (Time Limit Exceeded - TLE)",
                    "contenido": "Un bucle infinito ocurre si la condición de parada del ciclo nunca se vuelve falsa. En el desarrollo profesional, esto cuelga servidores e inutiliza APIs. El sistema del Juez Online de LogicWeb corta el proceso a los 3 segundos lanzando un error TLE para proteger los recursos y enseñarte a escribir condiciones seguras."
                },
                {
                    "subtitulo": "3. Eficiencia y Pruebas Algorítmicas",
                    "contenido": "Diseñar un algoritmo no es solo lograr que funcione, sino que sea eficiente. Por ejemplo, al evaluar si un número es primo, en lugar de dividir desde 2 hasta N-1, es matemáticamente suficiente dividir hasta la raíz cuadrada de N (√N), reduciendo drásticamente las iteraciones necesarias de O(N) a O(√N)."
                }
            ]
        }
    else:
        return redirect(url_for('theory.learning_path'))

    return render_template(
        'theory/unit.html',
        unit_id=unit_id,
        titulo=titulo,
        teoria=teoria,
        ejercicios=ejercicios
    )
