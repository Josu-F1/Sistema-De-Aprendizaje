"""
Blueprint de Ejercicios Interactivos y Juez Online - LogicWeb UTA
Controlador Flask para procesar formularios interactivos, delegar ejecuciones a C++
y devolver respuestas en JSON estructurado para consumo asíncrono con Fetch API.
"""

from flask import Blueprint, render_template, request, jsonify, g, flash, redirect, url_for, current_app
from app.infrastructure.web.auth import login_required
from app.infrastructure.database.repositories import SqliteEjercicioRepository, SqliteIntentoRepository
from app.infrastructure.services.cpp_runner import SubprocessCppRunner
from app.application.use_cases.exercise_use_cases import ObtenerEjercicioPorIdUseCase, EjecutarEjercicioUseCase
from app.domain.exceptions import LogicWebException, IntentoInvalido

interactive_bp = Blueprint('interactive', __name__, url_prefix='/interactive')

@interactive_bp.route('/<int:ejercicio_id>', methods=['GET'])
@login_required
def view_interactive(ejercicio_id: int):
    """Muestra la vista de compilación e interacción del ejercicio."""
    try:
        ejercicio_repo = SqliteEjercicioRepository()
        use_case = ObtenerEjercicioPorIdUseCase(ejercicio_repo)
        ejercicio = use_case.ejecutar(ejercicio_id)
        
        # Obtener todos los intentos del estudiante para este ejercicio en particular
        intento_repo = SqliteIntentoRepository()
        ultimos_intentos = intento_repo.obtener_por_usuario_y_ejercicio(g.usuario.id, ejercicio_id)
        
    except LogicWebException as e:
        flash(e.message, "danger")
        return redirect(url_for('theory.learning_path'))

    # Configuración de campos dinámicos para dibujar el formulario HTML según el binario C++ de destino
    formulario_config = []
    binario = ejercicio.ruta_binario_cpp.lower()
    if binario == "factorial":
        formulario_config = [
            {"id": "n", "label": "Ingrese el valor de n:", "tipo": "number", "placeholder": "Ej. 5 (positivo)", "help": "Prueba valores negativos o mayores a 12 para observar límites de C++."}
        ]
    elif binario == "bisiesto":
        formulario_config = [
            {"id": "year", "label": "Ingrese el año:", "tipo": "number", "placeholder": "Ej. 2024", "help": "Prueba años divisibles para 4, 100, 400. Prueba ingresar 0 para un error de Runtime."}
        ]
    elif binario == "primo":
        formulario_config = [
            {"id": "number", "label": "Ingrese el número entero:", "tipo": "number", "placeholder": "Ej. 17", "help": "Prueba números primos, compuestos, menores que 1, o 0."}
        ]
    elif binario == "ordenar":
        formulario_config = [
            {"id": "a", "label": "Primer número (a):", "tipo": "number", "placeholder": "Ej. 15", "help": ""},
            {"id": "b", "label": "Segundo número (b):", "tipo": "number", "placeholder": "Ej. 3", "help": ""},
            {"id": "c", "label": "Tercer número (c):", "tipo": "number", "placeholder": "Ej. 82", "help": ""}
        ]

    return render_template(
        'interactive/workspace.html',
        ejercicio=ejercicio,
        formulario=formulario_config,
        intentos=ultimos_intentos
    )


@interactive_bp.route('/<int:ejercicio_id>/run', methods=['POST'])
@login_required
def run_exercise(ejercicio_id: int):
    """
    Endpoint AJAX para la ejecución de C++ y obtención del veredicto del Online Judge.
    Procesa peticiones JSON asíncronas y retorna respuestas formateadas.
    """
    try:
        # Extraer entradas del cliente (soporta JSON o Form normal)
        if request.is_json:
            inputs = request.get_json()
        else:
            inputs = request.form.to_dict()
            
        # Repositorios e infraestructura
        ejercicio_repo = SqliteEjercicioRepository()
        intento_repo = SqliteIntentoRepository()
        
        # Instanciar el ejecutor de subprocesos apuntando al directorio raíz del proyecto
        cpp_runner = SubprocessCppRunner(base_dir=current_app.config["ROOT_DIR"])
        
        # Ejecutar Caso de Uso
        use_case = EjecutarEjercicioUseCase(ejercicio_repo, intento_repo, cpp_runner)
        resultado = use_case.ejecutar(
            usuario_id=g.usuario.id,
            ejercicio_id=ejercicio_id,
            inputs=inputs
        )
        
        return jsonify({
            "success": True,
            "intento_id": resultado["intento_id"],
            "estado_oj": resultado["estado_oj"],
            "salida": resultado["salida"],
            "tiempo_ejecucion": resultado["tiempo_ejecucion"],
            "feedback": resultado["feedback"]
        }), 200

    except IntentoInvalido as e:
        return jsonify({
            "success": False,
            "error": e.message
        }), 400
    except LogicWebException as e:
        return jsonify({
            "success": False,
            "error": e.message
        }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Error interno en el servidor de evaluación: {str(e)}"
        }), 500
