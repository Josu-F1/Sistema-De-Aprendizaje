"""
Inicializador de la Aplicación Flask (Factory Pattern) - LogicWeb UTA
Orquesta la integración de SQLAlchemy, registra Blueprints y realiza la semilla (seeding) automática de la base de datos sqlite.
"""

import os
from flask import Flask, redirect, url_for, session, g
from config import Config
from app.infrastructure.database.models import db, ExerciseModel

def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Inicializar Base de Datos
    db.init_app(app)

    # Registrar Blueprints
    from app.infrastructure.web.auth import auth_bp
    from app.infrastructure.web.theory import theory_bp
    from app.infrastructure.web.solved import solved_bp
    from app.infrastructure.web.interactive import interactive_bp
    from app.infrastructure.web.reports import reports_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(theory_bp)
    app.register_blueprint(solved_bp)
    app.register_blueprint(interactive_bp)
    app.register_blueprint(reports_bp)

    # Redirección en el punto de entrada raíz
    @app.route('/')
    def index():
        if 'usuario_id' in session:
            return redirect(url_for('theory.learning_path'))
        return redirect(url_for('auth.login'))

    # Inicializar Base de Datos e Inyectar Ejercicios Base
    with app.app_context():
        db.create_all()
        _seeding_ejercicios_base()

    return app


def _seeding_ejercicios_base():
    """Siembra los ejercicios por defecto en la base de datos SQLite si no están ya registrados."""
    # Verificar si ya existen ejercicios registrados
    if ExerciseModel.query.count() == 0:
        ejercicios_base = [
            ExerciseModel(
                id=1,
                unidad_id=1,
                titulo="Factorial de un Número Entero",
                descripcion_caso_real=(
                    "En una embotelladora automatizada, se requiere calcular las combinaciones óptimas de embalajes "
                    "utilizando factoriales. Si ingresas valores negativos o números muy altos (mayores a 12), el acumulador "
                    "de C++ sufrirá un desbordamiento de enteros (overflow). ¡Compruébalo interactuando!"
                ),
                pseudocodigo=(
                    "Algoritmo Factorial\n"
                    "  Escribir \"Ingrese n:\"\n"
                    "  Leer n\n"
                    "  Si n < 0 Entonces\n"
                    "    Escribir \"No definido para negativos\"\n"
                    "  Sino\n"
                    "    fact <- 1\n"
                    "    Para i <- 1 Hasta n Hacer\n"
                    "      fact <- fact * i\n"
                    "    FinPara\n"
                    "    Escribir \"Resultado: \", fact\n"
                    "  FinSi\n"
                    "FinAlgoritmo"
                ),
                diagrama_ruta="circulo_unidad1_factorial.svg",
                ruta_binario_cpp="factorial"
            ),
            ExerciseModel(
                id=2,
                unidad_id=1,
                titulo="Cálculo de Año Bisiesto",
                descripcion_caso_real=(
                    "Los sistemas de reserva de aerolíneas deben determinar años bisiestos con precisión para no desfasar "
                    "las fechas de viaje de los pasajeros. Aquí comprobarás cómo los condicionales anidados en C++ controlan "
                    "reglas con el operador módulo `%` y qué pasa si ingresas años inválidos."
                ),
                pseudocodigo=(
                    "Algoritmo Bisiesto\n"
                    "  Escribir \"Ingrese año:\"\n"
                    "  Leer year\n"
                    "  Si (year % 4 = 0 Y year % 100 != 0) O (year % 400 = 0) Entonces\n"
                    "    Escribir \"Año es BISIESTO\"\n"
                    "  Sino\n"
                    "    Escribir \"Año es NO BISIESTO\"\n"
                    "  FinSi\n"
                    "FinAlgoritmo"
                ),
                diagrama_ruta="circulo_unidad1_bisiesto.svg",
                ruta_binario_cpp="bisiesto"
            ),
            ExerciseModel(
                id=3,
                unidad_id=2,
                titulo="Verificador de Números Primos",
                descripcion_caso_real=(
                    "Los sistemas criptográficos de internet usan números primos gigantes para proteger transacciones. "
                    "Este algoritmo utiliza una optimización matemática crucial en C++ dividiendo únicamente hasta √N "
                    "(`i * i <= N`) para evitar bucles de millones de iteraciones y mejorar la eficiencia computacional."
                ),
                pseudocodigo=(
                    "Algoritmo Primos\n"
                    "  Escribir \"Ingrese número:\"\n"
                    "  Leer n\n"
                    "  Si n <= 1 Entonces\n"
                    "    Escribir \"NO PRIMO\"\n"
                    "  Sino\n"
                    "    es_primo <- Verdadero\n"
                    "    Para i <- 2 Hasta RaizCuadrada(n) Hacer\n"
                    "      Si n % i = 0 Entonces\n"
                    "        es_primo <- Falso\n"
                    "        Romper\n"
                    "      FinSi\n"
                    "    FinPara\n"
                    "    Si es_primo Entonces\n"
                    "      Escribir \"Es PRIMO\"\n"
                    "    Sino\n"
                    "      Escribir \"Es NO PRIMO\"\n"
                    "    FinSi\n"
                    "  FinSi\n"
                    "FinAlgoritmo"
                ),
                diagrama_ruta="circulo_unidad2_primo.svg",
                ruta_binario_cpp="primo"
            ),
            ExerciseModel(
                id=4,
                unidad_id=2,
                titulo="Ordenamiento de 3 Números",
                descripcion_caso_real=(
                    "Los sistemas de radar y piloto automático de vehículos autónomos capturan múltiples lecturas de "
                    "distancias a obstáculos y deben ordenarlos de forma ascendente e instantánea para aplicar los frenos "
                    "de emergencia. Este ejercicio simula la lógica básica de ordenación."
                ),
                pseudocodigo=(
                    "Algoritmo OrdenarTres\n"
                    "  Escribir \"Ingrese a, b, c:\"\n"
                    "  Leer a, b, c\n"
                    "  Si a > b Entonces Intercambiar(a, b) FinSi\n"
                    "  Si b > c Entonces Intercambiar(b, c) FinSi\n"
                    "  Si a > b Entonces Intercambiar(a, b) FinSi\n"
                    "  Escribir \"Ordenados: \", a, b, c\n"
                    "FinAlgoritmo"
                ),
                diagrama_ruta="circulo_unidad2_ordenar.svg",
                ruta_binario_cpp="ordenar"
            )
        ]
        
        for ej in ejercicios_base:
            db.session.add(ej)
            
        db.session.commit()
        print("[+] Se siembran los 4 ejercicios académicos por defecto en SQLite.")
