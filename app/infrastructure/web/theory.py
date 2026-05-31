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
    
    # Agrupar ejercicios por unidad para el mapa (6 unidades con 4 ejercicios cada una)
    unidades_data = [
        {
            "id": 1,
            "titulo": "Unidad 1: Fundamentos y Condicionales",
            "descripcion": "Bases de la lógica y toma de decisiones."
        },
        {
            "id": 2,
            "titulo": "Unidad 2: Ciclos y Bucles Iterativos",
            "descripcion": "Domina la repetición y optimización."
        },
        {
            "id": 3,
            "titulo": "Unidad 3: Funciones y Modularización",
            "descripcion": "Divide y vencerás en el código."
        },
        {
            "id": 4,
            "titulo": "Unidad 4: Arreglos y Estructuras de Datos",
            "descripcion": "Gestión de colecciones de datos."
        },
        {
            "id": 5,
            "titulo": "Unidad 5: Punteros y Gestión de Memoria",
            "descripcion": "Control total sobre el hardware."
        },
        {
            "id": 6,
            "titulo": "Unidad 6: Programación Orientada a Objetos",
            "descripcion": "Modelando el mundo real con C++."
        }
    ]

    mapa_unidades = []
    for u in unidades_data:
        ejercicios_unidad = [e for e in ejercicios if e.unidad_id == u["id"]]
        mapa_unidades.append({
            "id": u["id"],
            "titulo": u["titulo"],
            "descripcion": u["descripcion"],
            "ejercicios": ejercicios_unidad,
            "completados": estadisticas["progreso_unidades"][u["id"]]["completados"],
            "total": estadisticas["progreso_unidades"][u["id"]]["total"]
        })

    # Datos estructurados para dibujar la ruta educativa en el frontend
    mapa_ruta = {
        "unidades": mapa_unidades,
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


# Diccionario Académico de Teoría de Lógica y Algoritmos (LogicWeb UTA)
UNIDADES_TEORIA = {
    1: {
        "titulo": "Unidad 1: Fundamentos y Condicionales",
        "introduccion": "Las estructuras condicionales permiten alterar el flujo secuencial de un programa basándose en el cumplimiento de una condición lógica.",
        "logica_algoritmos": "En lógica de programación, un algoritmo es una secuencia lógica, finita y definida de pasos. Para tomar decisiones, se evalúan expresiones booleanas (que resultan en Verdadero o Falso) mediante operadores relacionales (>, <, ==, !=) y lógicos (AND, OR, NOT). Los diagramas de flujo representan estas bifurcaciones con rombos de decisión.",
        "sintaxis_cpp": "En C++ declaramos variables con tipos específicos como int, float, double y char. Las bifurcaciones se implementan con 'if', 'else if', 'else', o 'switch-case' para selecciones múltiples de valores constantes discretos.",
        "secciones": [
            {"subtitulo": "1. Variables y Tipos de Datos", "contenido": "Todo dato ocupa un espacio en memoria. C++ es fuertemente tipado: 'int' (enteros de 32 bits con signo), 'float' y 'double' (números con punto decimal), y 'char' (caracteres de 8 bits)."},
            {"subtitulo": "2. Control de Flujo Selectivo (if/else)", "contenido": "Permite ejecutar un bloque de código alternativo. Ejemplo: if (condicion) { // código } else { // código alternativo }"},
            {"subtitulo": "3. Bifurcación Estructurada (Switch-Case)", "contenido": "Evalúa una variable contra múltiples constantes discretas. Requiere la palabra clave 'break' al final de cada caso para evitar la ejecución en cascada."}
        ],
        "ejercicio_referencia": {
            "titulo": "Clasificación de Notas Académicas",
            "descripcion": "Un docente de la UTA requiere convertir notas de exámenes (de 0 a 100) a calificaciones cualitativas equivalentes (A, B, C, D o F) usando condicionales anidados if-else en C++.",
            "pseudocodigo": "Algoritmo ClasificarNota\n  Leer nota\n  Si nota >= 90 Entonces\n    Escribir \"Calificacion: A\"\n  Sino Si nota >= 80 Entonces\n    Escribir \"Calificacion: B\"\n  Sino Si nota >= 70 Entonces\n    Escribir \"Calificacion: C\"\n  Sino Si nota >= 60 Entonces\n    Escribir \"Calificacion: D\"\n  Sino\n    Escribir \"Calificacion: F\"\n  FinSi\nFinAlgoritmo",
            "codigo_cpp": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int nota;\n    cout << \"Ingrese la nota (0-100): \";\n    if (cin >> nota) {\n        if (nota >= 90) cout << \"Calificacion: A\" << endl;\n        else if (nota >= 80) cout << \"Calificacion: B\" << endl;\n        else if (nota >= 70) cout << \"Calificacion: C\" << endl;\n        else if (nota >= 60) cout << \"Calificacion: D\" << endl;\n        else cout << \"Calificacion: F\" << endl;\n    }\n    return 0;\n}"
        }
    },
    2: {
        "titulo": "Unidad 2: Ciclos y Bucles Iterativos",
        "introduccion": "Los bucles permiten repetir instrucciones un número determinado de veces o mientras se cumpla una condición.",
        "logica_algoritmos": "El diseño de bucles requiere definir con precisión una condición de parada lógica. Si la condición nunca es falsa, ocurre un bucle infinito (que en sistemas de evaluación interactivos provoca un error TLE - Time Limit Exceeded). Los contadores e incrementos controlan el progreso de la iteración.",
        "sintaxis_cpp": "C++ cuenta con tres estructuras repetitivas estándar: 'for' (ideal para iteraciones con rango conocido), 'while' (evalúa la condición antes de entrar al ciclo) y 'do-while' (garantiza que el bloque se ejecute al menos una vez antes de evaluar la condición).",
        "secciones": [
            {"subtitulo": "1. Estructura Iterativa 'for'", "contenido": "Sintaxis: for (inicializacion; condicion; incremento) { // cuerpo }. Controlado por un contador que avanza en cada paso."},
            {"subtitulo": "2. Bucles Condicionales (while & do-while)", "contenido": "El ciclo 'while' se repite cero o más veces. El 'do-while' evalúa al final, por lo que se ejecuta una o más veces. Ideales para validaciones de entrada."},
            {"subtitulo": "3. Bucles Anidados y Control de Saltos", "contenido": "Un ciclo dentro de otro permite recorrer dos dimensiones (como matrices o tablas). 'break' interrumpe el ciclo actual; 'continue' salta al siguiente incremento."}
        ],
        "ejercicio_referencia": {
            "titulo": "Suma de Valores Pares en Rango",
            "descripcion": "Un sensor requiere acumular la suma únicamente de los números pares detectados en un intervalo desde 1 hasta un valor límite N ingresado por el usuario.",
            "pseudocodigo": "Algoritmo SumarPares\n  Leer N\n  suma <- 0\n  Para i <- 1 Hasta N Hacer\n    Si i % 2 == 0 Entonces\n      suma <- suma + i\n    FinSi\n  FinPara\n  Escribir \"La suma es: \", suma\nFinAlgoritmo",
            "codigo_cpp": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int n, suma = 0;\n    cout << \"Ingrese el limite N: \";\n    if (cin >> n) {\n        for (int i = 1; i <= n; i++) {\n            if (i % 2 == 0) {\n                suma += i;\n            }\n        }\n        cout << \"Suma de pares: \" << suma << endl;\n    }\n    return 0;\n}"
        }
    },
    3: {
        "titulo": "Unidad 3: Funciones y Modularización",
        "introduccion": "Dividir un programa en funciones facilita el mantenimiento, la reutilización y la legibilidad del código.",
        "logica_algoritmos": "El principio de 'Divide y Vencerás' descompone problemas complejos en submódulos o subalgoritmos. Cada subalgoritmo recibe parámetros (entradas) y devuelve un resultado (salida). La recursividad ocurre cuando un algoritmo se define en términos de sí mismo, requiriendo un caso base para evitar la recursión infinita.",
        "sintaxis_cpp": "Toda función requiere un prototipo (declaración) y una implementación. Los parámetros pueden pasarse por valor (creando una copia en el stack) o por referencia (usando el operador '&' que apunta directamente a la variable original, optimizando memoria).",
        "secciones": [
            {"subtitulo": "1. Prototipos e Implementación", "contenido": "El prototipo le indica al compilador la firma de la función (tipo de retorno, nombre y parámetros). Ejemplo: int calcularFactorial(int n);"},
            {"subtitulo": "2. Paso por Valor vs Referencia", "contenido": "El paso por referencia (ej. void swap(int &a, int &b)) permite modificar las variables originales directamente desde la función llamada."},
            {"subtitulo": "3. Recursividad", "contenido": "Una función recursiva consta de un caso base (donde se detiene) y un caso recursivo (donde se invoca a sí misma con argumentos reducidos)."}
        ],
        "ejercicio_referencia": {
            "titulo": "Cálculo de Área de Cilindro Modularizado",
            "descripcion": "Desarrollar un algoritmo que calcule el área de un cilindro delegando la lógica del área de la base y del área lateral a funciones independientes en C++.",
            "pseudocodigo": "Funcion calcularBase(r)\n  Retornar 3.14159 * r * r\nFinFuncion\n\nFuncion calcularLateral(r, h)\n  Retornar 2 * 3.14159 * r * h\nFinFuncion\n\nAlgoritmo AreaCilindro\n  Leer radio, altura\n  total <- 2 * calcularBase(radio) + calcularLateral(radio, altura)\n  Escribir \"Area total: \", total\nFinAlgoritmo",
            "codigo_cpp": "#include <iostream>\nusing namespace std;\n\nconst double PI = 3.14159265;\n\ndouble areaBase(double r) {\n    return PI * r * r;\n}\n\ndouble areaLateral(double r, double h) {\n    return 2 * PI * r * h;\n}\n\nint main() {\n    double radio, altura;\n    cout << \"Ingrese radio y altura: \";\n    if (cin >> radio >> altura) {\n        double total = 2 * areaBase(radio) + areaLateral(radio, altura);\n        cout << \"Area total: \" << total << endl;\n    }\n    return 0;\n}"
        }
    },
    4: {
        "titulo": "Unidad 4: Arreglos y Estructuras de Datos",
        "introduccion": "Los arreglos permiten agrupar múltiples valores del mismo tipo bajo un solo nombre identificador.",
        "logica_algoritmos": "Los arreglos son estructuras lineales contiguas en memoria. La indexación comienza en cero (0). Los algoritmos de búsqueda (lineal o binaria) y ordenamiento (burbuja, inserción, quicksort) manipulan los elementos a través de sus índices de posición.",
        "sintaxis_cpp": "Declaración: tipo nombre[tamaño];. Para matrices bidimensionales: tipo nombre[filas][columnas];. Las cadenas de texto en C++ clásico son arreglos de caracteres ('char str[]') terminados en el caracter nulo '\\0', o el objeto dinámico 'std::string'.",
        "secciones": [
            {"subtitulo": "1. Arreglos Unidimensionales (Vectores)", "contenido": "Colección de elementos indexados desde 0 hasta N-1. Se recorren eficientemente usando un ciclo 'for' controlado por el índice."},
            {"subtitulo": "2. Arreglos Multidimensionales (Matrices)", "contenido": "Representan tablas bidimensionales de datos. Requieren ciclos anidados para su recorrido e inicialización (uno para filas y otro para columnas)."},
            {"subtitulo": "3. Manipulación de Cadenas", "contenido": "C++ maneja cadenas mediante 'std::string' de la librería <string>, permitiendo concatenar (+), comparar (==) y obtener su longitud (.length()) de forma segura."}
        ],
        "ejercicio_referencia": {
            "titulo": "Búsqueda del Valor Mayor en Lecturas",
            "descripcion": "Leer un conjunto de 7 lecturas de sensores climáticos almacenadas en un arreglo unidimensional para determinar cuál fue la temperatura máxima registrada.",
            "pseudocodigo": "Algoritmo TemperaturaMaxima\n  Leer arreglo temps de tam 7\n  maximo <- temps[0]\n  Para i <- 1 Hasta 6 Hacer\n    Si temps[i] > maximo Entonces\n      maximo <- temps[i]\n    FinSi\n  FinPara\n  Escribir \"Temperatura maxima: \", maximo\nFinAlgoritmo",
            "codigo_cpp": "#include <iostream>\nusing namespace std;\n\nint main() {\n    double temps[7];\n    cout << \"Ingrese 7 lecturas de temperatura: \";\n    for (int i = 0; i < 7; i++) {\n        cin >> temps[i];\n    }\n    double maximo = temps[0];\n    for (int i = 1; i < 7; i++) {\n        if (temps[i] > maximo) {\n            maximo = temps[i];\n        }\n    }\n    cout << \"Lectura maxima: \" << maximo << endl;\n    return 0;\n}"
        }
    },
    5: {
        "titulo": "Unidad 5: Punteros y Gestión de Memoria",
        "introduccion": "Los punteros son variables que almacenan direcciones de memoria, permitiendo un control directo sobre el hardware.",
        "logica_algoritmos": "La memoria de una aplicación se divide en Stack (memoria estática de ejecución rápida controlada automáticamente) y Heap (memoria dinámica grande administrada por el programador). Los punteros permiten acceder, leer y escribir datos directamente en las direcciones físicas del hardware.",
        "sintaxis_cpp": "Declaración de puntero: int* ptr;. Operador '&' obtiene la dirección de una variable. Operador '*' desreferencia (accede al valor). Para memoria dinámica en el Heap se usa 'new' para asignar y obligatoriamente 'delete' para liberar y evitar memory leaks.",
        "secciones": [
            {"subtitulo": "1. Direccionamiento y Desreferenciación", "contenido": "Si 'int x = 5;', entonces '&x' es su dirección en memoria (ej. 0x7ffe) y '*ptr' accede o modifica el valor contenido en esa dirección."},
            {"subtitulo": "2. Memoria Dinámica (New y Delete)", "contenido": "Permite reservar memoria de tamaño variable durante la ejecución del programa. Ejemplo: int* arr = new int[tam]; ... delete[] arr;"},
            {"subtitulo": "3. Aritmética de Punteros", "contenido": "Sumar 1 a un puntero lo desplaza al siguiente bloque de memoria contiguo según el tamaño de su tipo de dato. Es la base de la navegación en arreglos."}
        ],
        "ejercicio_referencia": {
            "titulo": "Duplicación In-Situ usando Punteros",
            "descripcion": "Escribir una función que reciba la dirección de memoria de una variable y multiplique su valor por dos directamente, alterando la variable original en main sin retornar nada.",
            "pseudocodigo": "Procedimiento duplicar(ptrVal)\n  *ptrVal <- *ptrVal * 2\nFinProcedimiento\n\nAlgoritmo DuplicarVariable\n  Leer x\n  duplicar(direccion_de_x)\n  Escribir \"Duplicado: \", x\nFinAlgoritmo",
            "codigo_cpp": "#include <iostream>\nusing namespace std;\n\nvoid duplicar(int* ptr) {\n    if (ptr != nullptr) {\n        *ptr = (*ptr) * 2;\n    }\n}\n\nint main() {\n    int x;\n    cout << \"Ingrese el valor de x: \";\n    if (cin >> x) {\n        duplicar(&x);\n        cout << \"Valor modificado: \" << x << endl;\n    }\n    return 0;\n}"
        }
    },
    6: {
        "titulo": "Unidad 6: Programación Orientada a Objetos",
        "introduccion": "El paradigma POO organiza el software en 'objetos' que combinan datos (atributos) y lógica de comportamiento (métodos).",
        "logica_algoritmos": "La POO abstrae entidades de la vida real en clases. Se rige por cuatro pilares: Abstracción (filtrar detalles irrelevantes), Encapsulamiento (ocultar el estado interno y exponer interfaces controladas), Herencia (reutilizar código creando jerarquías) y Polimorfismo (comportamientos diferentes bajo la misma firma).",
        "sintaxis_cpp": "Se definen clases con la palabra clave 'class'. Se especifican secciones de acceso: 'public' (accesible desde fuera), 'private' (solo interno) y 'protected' (accesible por clases derivadas). La herencia se declara como: class Perro : public Animal.",
        "secciones": [
            {"subtitulo": "1. Clases, Objetos y Constructores", "contenido": "La clase define la plantilla; el objeto es la instancia en memoria. Los constructores inicializan los atributos automáticamente al instanciar el objeto."},
            {"subtitulo": "2. Encapsulamiento y Métodos de Acceso", "contenido": "Protege los datos internos declarándolos como 'private'. Se accede a ellos de forma segura mediante métodos públicos 'getters' y 'setters'."},
            {"subtitulo": "3. Herencia y Polimorfismo", "contenido": "La herencia permite extender clases. El polimorfismo se implementa mediante funciones miembro virtuales ('virtual') y punteros a la clase base."}
        ],
        "ejercicio_referencia": {
            "titulo": "Simulador de Cuenta Bancaria Encapsulada",
            "descripcion": "Modelar una cuenta de ahorros mediante una clase en C++ que encapsule el saldo de forma privada, exponiendo métodos públicos para depositar y retirar fondos con validación de saldos.",
            "pseudocodigo": "Clase CuentaBancaria\n  Privado: saldo\n  Publico:\n    Metodo depositar(m)\n      saldo <- saldo + m\n    Metodo retirar(m)\n      Si saldo >= m Entonces\n        saldo <- saldo - m\n        Retornar Verdadero\n      Sino\n        Retornar Falso\n      FinSi\n    Metodo obtenerSaldo()\n      Retornar saldo\nFinClase",
            "codigo_cpp": "#include <iostream>\nusing namespace std;\n\nclass CuentaBancaria {\nprivate:\n    double saldo;\npublic:\n    CuentaBancaria() : saldo(0.0) {}\n    void depositar(double m) {\n        if (m > 0) saldo += m;\n    }\n    bool retirar(double m) {\n        if (m > 0 && saldo >= m) {\n            saldo -= m;\n            return true;\n        }\n        return false;\n    }\n    double obtenerSaldo() const {\n        return saldo;\n    }\n};\n\nint main() {\n    CuentaBancaria cuenta;\n    cuenta.depositar(150.0);\n    if (cuenta.retirar(80.0)) {\n        cout << \"Retiro exitoso. Saldo: $\" << cuenta.obtenerSaldo() << endl;\n    } else {\n        cout << \"Fondos insuficientes.\" << endl;\n    }\n    return 0;\n}"
        }
    }
}

@theory_bp.route('/unit/<int:unit_id>')
@login_required
def unit_details(unit_id: int):
    """Muestra la teoría académica de la unidad seleccionada."""
    ejercicio_repo = SqliteEjercicioRepository()
    ejercicios = [e for e in ejercicio_repo.obtener_todos() if e.unidad_id == unit_id]
    
    teoria_actual = UNIDADES_TEORIA.get(unit_id)
    if not teoria_actual:
        return redirect(url_for('theory.learning_path'))

    return render_template(
        'theory/unit.html',
        unit_id=unit_id,
        titulo=teoria_actual["titulo"],
        teoria=teoria_actual,
        ejercicios=ejercicios
    )

@theory_bp.route('/material')
@login_required
def study_material():
    """Renderiza el módulo central de materia (Teoría y Ejercicios Resueltos paso a paso)."""
    ejercicio_repo = SqliteEjercicioRepository()
    todos_ejercicios = ejercicio_repo.obtener_todos()

    # Estructurar las unidades con sus contenidos teóricos y ejercicios resueltos correspondientes
    unidades_material = []
    for uid, teoria in UNIDADES_TEORIA.items():
        ejercicios_unidad = [e for e in todos_ejercicios if e.unidad_id == uid]
        unidades_material.append({
            "id": uid,
            "titulo": teoria["titulo"],
            "introduccion": teoria["introduccion"],
            "logica_algoritmos": teoria["logica_algoritmos"],
            "sintaxis_cpp": teoria["sintaxis_cpp"],
            "secciones": teoria["secciones"],
            "ejercicio_referencia": teoria["ejercicio_referencia"],
            "ejercicios": ejercicios_unidad
        })

    return render_template(
        'theory/material.html',
        unidades=unidades_material
    )

