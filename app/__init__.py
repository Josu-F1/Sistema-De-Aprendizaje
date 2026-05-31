"""
Inicializador de la Aplicación Flask (Factory Pattern) - LogicWeb UTA
Orquesta la integración de SQLAlchemy, registra Blueprints y realiza la semilla (seeding) automática de la base de datos sqlite.
"""

import os
from flask import Flask, redirect, url_for, session, g, render_template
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
        return render_template('index.html')

    # Inicializar Base de Datos e Inyectar Ejercicios Base
    with app.app_context():
        db.create_all()
        _seeding_ejercicios_base()

    return app


def _seeding_ejercicios_base():
    """Siembra inicial de los 24 ejercicios académicos con C++ integrado."""
    from app.infrastructure.database.models import ExerciseModel
    import os

    # Si hay 24 ejercicios y todos tienen código fuente, no hacemos nada
    if ExerciseModel.query.count() == 24 and ExerciseModel.query.filter(ExerciseModel.codigo_fuente_cpp.isnot(None)).count() == 24:
        return

    # Leer contenidos de C++ para sembrar
    src_path = os.path.join(os.getcwd(), "cpp_modules", "src")
    cpp_codes = {}
    try:
        for f in ["factorial.cpp", "bisiesto.cpp", "primo.cpp", "ordenar.cpp"]:
            f_full_path = os.path.join(src_path, f)
            if os.path.exists(f_full_path):
                with open(f_full_path, "r", encoding="utf-8") as f_file:
                    cpp_codes[f.split(".")[0]] = f_file.read()
    except Exception as e:
        print(f"[!] Error leyendo código C++ para seeding: {e}")

    # Si ya existen registros, los actualizamos para evitar borrar y recrear (preserva claves foráneas)
    if ExerciseModel.query.count() == 24:
        print("[*] Sincronizando código fuente C++ de ejercicios existentes...")
        for ej in ExerciseModel.query.all():
            if not ej.codigo_fuente_cpp:
                ej.codigo_fuente_cpp = cpp_codes.get(ej.ruta_binario_cpp, "// Código fuente no disponible")
        db.session.commit()
        print("[+] Códigos fuente C++ actualizados con éxito.")
        return

    # Limpiar tabla para evitar duplicados si el conteo es incorrecto y volver a sembrar
    ExerciseModel.query.delete()
    db.session.commit()

    ejercicios_base = []
    
    # Leer contenidos de C++ para sembrar
    src_path = os.path.join(os.getcwd(), "cpp_modules", "src")
    cpp_codes = {}
    try:
        for f in ["factorial.cpp", "bisiesto.cpp", "primo.cpp", "ordenar.cpp"]:
            f_full_path = os.path.join(src_path, f)
            if os.path.exists(f_full_path):
                with open(f_full_path, "r", encoding="utf-8") as f_file:
                    cpp_codes[f.split(".")[0]] = f_file.read()
    except Exception as e:
        print(f"[!] Error leyendo código C++ para seeding: {e}")

    # Estructura: (id, unidad_id, titulo, binario_cpp, descripcion, pseudocodigo)
    datos_ejercicios = [
        # UNIDAD 1: Fundamentos y Condicionales
        (1, 1, "Variables y Tipos", "factorial", 
            "Aprende cómo C++ maneja la memoria y los tipos de datos básicos. En sistemas reales, elegir el tipo incorrecto puede causar pérdida de precisión.",
            "Algoritmo Variables\n  Escribir \"Declare variables de tipo int y float\"\n  Asignar valores y realizar operaciones aritméticas\nFinAlgoritmo"),
        (2, 1, "Cálculo de Bisiesto", "bisiesto",
            "Comprende el uso del operador módulo (%) y condicionales anidados para determinar años bisiestos con precisión astronómica.",
            "Algoritmo Bisiesto\n  Si (year % 4 == 0 y year % 100 != 0) o (year % 400 == 0) Entonces\n    Escribir \"Es Bisiesto\"\n  Sino\n    Escribir \"No es Bisiesto\"\n  FinSi\nFinAlgoritmo"),
        (3, 1, "Mayor de Tres Números", "ordenar",
            "Domina la lógica de comparación. Este algoritmo es fundamental para sistemas de ordenamiento y filtrado de datos.",
            "Algoritmo MayorDeTres\n  Si a > b Y a > c Entonces Leer a\n  Sino Si b > c Entonces Leer b\n  Sino Leer c\nFinAlgoritmo"),
        (4, 1, "Operaciones con Switch", "factorial",
            "El control de flujo con 'switch' es más eficiente que múltiples 'if' para menús y estados de aplicaciones.",
            "Algoritmo CalculadoraSimple\n  Seleccionar operacion\n    Caso '+': sumar()\n    Caso '-': restar()\n    Sino: Error\n  FinSeleccionar\nFinAlgoritmo"),
        
        # UNIDAD 2: Ciclos y Bucles
        (5, 2, "Bucle For: Factorial", "factorial",
            "El bucle 'for' es el estándar para iteraciones conocidas. Aquí calcularás el crecimiento exponencial de una función factorial.",
            "Algoritmo FactorialFor\n  Para i <- 1 Hasta n Hacer\n    fact <- fact * i\n  FinPara\nFinAlgoritmo"),
        (6, 2, "Bucle While: Verificador", "primo",
            "Usa 'while' para procesos cuya duración depende de una condición dinámica, como la validación de números primos.",
            "Algoritmo PrimoWhile\n  Mientras i * i <= n Hacer\n    Si n % i == 0 Entonces es_primo <- Falso\n  FinMientras\nFinAlgoritmo"),
        (7, 2, "Do-While: Menú Interactivo", "bisiesto",
            "Garantiza que el código se ejecute al menos una vez. Ideal para interfaces de usuario y validación de entradas.",
            "Algoritmo MenuInteractivo\n  Hacer\n    MostrarMenu()\n    Leer opcion\n  Mientras opcion != Salir\nFinAlgoritmo"),
        (8, 2, "Ciclos Anidados: Tablas", "primo",
            "Los ciclos dentro de ciclos permiten trabajar con estructuras multidimensionales y patrones complejos.",
            "Algoritmo TablasMultiplicar\n  Para i <- 1 Hasta 10 Hacer\n    Para j <- 1 Hasta 10 Hacer\n      Escribir i * j\n    FinPara\n  FinPara\nFinAlgoritmo"),
        
        # UNIDAD 3: Funciones
        (9, 3, "Paso por Valor: Área", "ordenar",
            "Aprende la encapsulación básica. Las funciones por valor protegen los datos originales de modificaciones accidentales.",
            "Funcion area(r)\n  Retornar 3.1416 * r * r\nFinFuncion"),
        (10, 3, "Paso por Referencia: Swap", "ordenar",
            "Usa punteros o referencias para modificar variables fuera del ámbito local de la función. Es vital para el rendimiento.",
            "Funcion Intercambiar(ref a, ref b)\n  temp <- a; a <- b; b <- temp\nFinFuncion"),
        (11, 3, "Recursividad: Potencia", "factorial",
            "La recursividad permite resolver problemas complejos dividiéndolos en subproblemas más simples e idénticos.",
            "Funcion Potencia(base, exp)\n  Si exp == 0 Entonces Retornar 1\n  Sino Retornar base * Potencia(base, exp-1)\nFinFuncion"),
        (12, 3, "MCD: Algoritmo de Euclides", "primo",
            "Uno de los algoritmos más antiguos y eficientes. Usa funciones para encontrar el máximo común divisor.",
            "Funcion MCD(a, b)\n  Si b == 0 Entonces Retornar a\n  Sino Retornar MCD(b, a % b)\nFinFuncion"),

        # UNIDAD 4: Arreglos
        (13, 4, "Vectores: Promedio", "ordenar",
            "Los arreglos permiten almacenar grandes volúmenes de datos del mismo tipo en posiciones contiguas de memoria.",
            "Algoritmo PromedioNotas\n  Para cada nota en Vector Hacer\n    suma <- suma + nota\n  FinPara\n  Retornar suma / N\nFinAlgoritmo"),
        (14, 4, "Búsqueda en Arreglos", "ordenar",
            "Aprende a localizar información dentro de colecciones de datos, una operación base en cualquier software.",
            "Algoritmo BuscarMaximo\n  Para i <- 1 Hasta N Hacer\n    Si Vector[i] > max Entonces max <- Vector[i]\n  FinPara\nFinAlgoritmo"),
        (15, 4, "Matrices: Traspuesta", "ordenar",
            "Domina los arreglos bidimensionales, esenciales para el procesamiento de imágenes y álgebra lineal.",
            "Algoritmo MatrizTraspuesta\n  Para i, j Hacer\n    B[j][i] <- A[i][j]\n  FinPara\nFinAlgoritmo"),
        (16, 4, "Cadenas: Inversión", "ordenar",
            "En C++, las cadenas son arreglos de caracteres. Manipularlas es clave para el procesamiento de texto.",
            "Algoritmo InvertirCadena\n  Para i desde N hasta 0 Hacer\n    Escribir Cadena[i]\n  FinPara\nFinAlgoritmo"),

        # UNIDAD 5: Punteros
        (17, 5, "Direcciones de Memoria", "factorial",
            "Entiende el concepto de dirección vs valor. Es lo que separa a un programador de C++ de otros lenguajes.",
            "Algoritmo PunteroBasico\n  ptr <- &variable\n  Escribir *ptr // Acceso al valor\nFinAlgoritmo"),
        (18, 5, "Arreglos y Punteros", "ordenar",
            "En C++, un arreglo es técnicamente un puntero constante al primer elemento. Aprende esta relación íntima.",
            "Algoritmo IterarConPunteros\n  Mientras ptr < final Hacer\n    Escribir *ptr; ptr++\n  FinMientras\nFinAlgoritmo"),
        (19, 5, "Memoria Dinámica (New)", "factorial",
            "Aprende a solicitar memoria al Sistema Operativo durante la ejecución (Heap) y la importancia de liberarla.",
            "Algoritmo MemoriaDinamica\n  p <- nuevo Entero[100]\n  // Usar y liberar\n  borrar p\nFinAlgoritmo"),
        (20, 5, "Punteros a Funciones", "primo",
            "Avanza hacia la programación funcional y callbacks pasando funciones como argumentos mediante punteros.",
            "Algoritmo CallbackPuntero\n  ejecutar(funcion_ptr, datos)\nFinAlgoritmo"),

        # UNIDAD 6: POO
        (21, 6, "Clases y Objetos", "bisiesto",
            "Inicia en el paradigma orientado a objetos. Modela el mundo real mediante clases y plantillas.",
            "Clase Coche\n  Atributos: color, marca\n  Metodos: arrancar(), frenar()\nFinClase"),
        (22, 6, "Constructores y Destructores", "bisiesto",
            "Gestiona el ciclo de vida de un objeto. Asegura que los recursos se inicialicen y liberen correctamente.",
            "Clase Base\n  Constructor: Inicializar()\n  Destructor: Limpiar()\nFinClase"),
        (23, 6, "Encapsulamiento", "bisiesto",
            "Protege la integridad de los datos usando especificadores de acceso (private, public, protected).",
            "Clase CuentaBancaria\n  Privado: saldo\n  Publico: depositar(), retirar()\nFinClase"),
        (24, 6, "Herencia y Polimorfismo", "bisiesto",
            "Crea jerarquías de clases para reutilizar código y permitir que una interfaz represente múltiples formas.",
            "Clase Animal -> Clase Perro\n  Perro hereda de Animal\n  Sobrescribe metodo Hablar()\nFinClase")
    ]

    for id_e, unidad, titulo, binario, desc, pseudo in datos_ejercicios:
        ejercicios_base.append(
            ExerciseModel(
                id=id_e,
                unidad_id=unidad,
                titulo=f"Reto #{id_e}: {titulo}",
                descripcion_caso_real=desc,
                pseudocodigo=pseudo,
                diagrama_ruta=f"unidad{unidad}_ej{id_e}.svg",
                ruta_binario_cpp=binario,
                codigo_fuente_cpp=cpp_codes.get(binario, "// Código fuente no disponible")
            )
        )

    db.session.bulk_save_objects(ejercicios_base)
    db.session.commit()
    print(f"[+] Se siembran los 24 ejercicios académicos con C++ integrado.")
