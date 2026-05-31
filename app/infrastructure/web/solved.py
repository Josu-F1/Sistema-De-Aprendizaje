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

# Catálogo completo de guías didácticas y casos reales para los 24 desafíos
GUIAS_ESTUDIO = {
    1: {
        "caso_real": "En microcontroladores y sistemas embebidos de la UTA, es crucial optimizar el uso de memoria. Declarar tipos incorrectos puede causar pérdidas de precisión en mediciones críticas de temperatura o desbordamientos.",
        "analisis_logico": [
            "Las variables en C++ reservan espacio específico en memoria RAM.",
            "Elegir el tipo correcto (int, float, char) optimiza el consumo de hardware.",
            "El desbordamiento (overflow) ocurre cuando un cálculo excede el límite del tipo de dato."
        ]
    },
    2: {
        "caso_real": "Los sistemas de reservas aéreas manejan calendarios que cruzan zonas horarias. Si un año bisiesto se calcula mal, las reservas del 29 de febrero se desfasarán, cancelando boletos automáticamente y perjudicando a los usuarios.",
        "analisis_logico": [
            "Un año es bisiesto si es divisible por 4 y no por 100, excepto si es divisible por 400.",
            "Los operadores lógicos AND (&&) y OR (||) permiten agrupar condiciones complejas.",
            "El operador módulo (%) calcula el residuo para verificar divisibilidad exacta."
        ]
    },
    3: {
        "caso_real": "En sensores hidráulicos redundantes en presas de agua, el sistema debe elegir la mayor de tres lecturas para activar compuertas de alivio. Un error de comparación podría causar inundaciones en zonas agrícolas.",
        "analisis_logico": [
            "Se reciben tres lecturas numéricas independientes.",
            "Se emplean condicionales anidados (if-else if-else) para descartar valores menores.",
            "La estructura asegura que un solo camino sea ejecutado, ahorrando tiempo de procesador."
        ]
    },
    4: {
        "caso_real": "Los menús interactivos de los cajeros automáticos del Banco UTA requieren responder al instante a la selección del usuario. Usar if-else anidados para múltiples opciones vuelve el código ineficiente y difícil de mantener.",
        "analisis_logico": [
            "Se evalúa el valor de una variable de opción discreta.",
            "La estructura 'switch' crea una tabla de saltos en memoria, siendo más rápida que 'if' sucesivos.",
            "Cada bloque de caso debe terminar con 'break' para evitar ejecutar otros bloques accidentalmente."
        ]
    },
    5: {
        "caso_real": "En una planta embotelladora automatizada, se requiere calcular el número total de combinaciones de lotes para empacar productos. La fórmula requiere factoriales. Si ocurre desbordamiento de memoria, la planta programará camiones con cantidades erróneas.",
        "analisis_logico": [
            "Para calcular N!, multiplicamos 1 * 2 * 3 * ... * N.",
            "Usamos un ciclo 'for' controlado por contador incrementado de 1 en 1.",
            "Control de límites: Si N > 12, superamos 2,147,483,647 (límite físico de int en C++), causando un overflow."
        ]
    },
    6: {
        "caso_real": "En la criptografía moderna que protege las transferencias bancarias (algoritmo RSA), se requiere verificar números primos gigantes. Si el validador falla, la clave criptográfica será vulnerable a hackeos.",
        "analisis_logico": [
            "Un número primo es divisible únicamente por 1 y por sí mismo.",
            "Optimización lógica: Basta evaluar divisores hasta la raíz cuadrada de N (i * i <= N) en lugar de evaluar hasta N-1.",
            "El ciclo 'while' se detiene con 'break' inmediatamente al encontrar el primer divisor."
        ]
    },
    7: {
        "caso_real": "Las terminales de punto de venta (POS) requieren una rutina de configuración obligatoria que se ejecute al menos una vez al encender el dispositivo antes de verificar las credenciales del operador.",
        "analisis_logico": [
            "Se requiere ejecutar el bloque de código antes de evaluar la condición de salida.",
            "El bucle 'do-while' evalúa la condición de permanencia al final de cada iteración.",
            "Asegura que el menú interactivo se muestre al menos una vez pase lo que pase."
        ]
    },
    8: {
        "caso_real": "Los generadores de grillas para escáneres acústicos y radares meteorológicos calculan coordenadas de reflectividad en dos dimensiones, cruzando distancias radiales con ángulos azimutales simultáneamente.",
        "analisis_logico": [
            "Se procesa una estructura de dos dimensiones (filas y columnas).",
            "Un ciclo interno corre por completo por cada paso individual del ciclo externo.",
            "La complejidad temporal resultante es de orden cuadrático, O(N * M)."
        ]
    },
    9: {
        "caso_real": "En software de modelado 3D de piezas mecánicas, el cálculo del área circular se delega a funciones por valor para garantizar que las coordenadas originales de la pieza no sean alteradas por error.",
        "analisis_logico": [
            "Las funciones por valor crean una copia local de la variable en el stack.",
            "Cualquier modificación dentro de la función no afecta a las variables del ámbito principal (main).",
            "Promueve la seguridad del código y el aislamiento de datos (inmutabilidad)."
        ]
    },
    10: {
        "caso_real": "En los intercambiadores de buffers de transmisión de datos en tiempo real (ej. streaming de video), copiar datos pesados causa latencia. Se debe intercambiar punteros o referencias directamente.",
        "analisis_logico": [
            "El paso por referencia (&) pasa la dirección original de memoria, no una copia.",
            "Modificar la variable dentro de la función altera directamente la variable original en main.",
            "Optimiza el uso de recursos al evitar duplicar estructuras de datos complejas en memoria."
        ]
    },
    11: {
        "caso_real": "Los simuladores de crecimiento de virus informáticos en redes cerradas calculan potencias exponenciales de dispersión. Implementarlo de forma iterativa requiere mucha memoria de pila en simulaciones paralelas.",
        "analisis_logico": [
            "El cálculo de potencia se divide en subproblemas recursivos: base * potencia(base, exp - 1).",
            "Se define obligatoriamente un caso base (exponente == 0) para detener el proceso.",
            "Cada llamada añade una trama de activación al stack de memoria."
        ]
    },
    12: {
        "caso_real": "Los routers de telecomunicaciones requieren encontrar el máximo divisor de frecuencia de paquetes para sincronizar transmisiones ópticas. El algoritmo de Euclides halla esto de forma recursiva al instante.",
        "analisis_logico": [
            "El algoritmo de Euclides reduce el cálculo aplicando propiedades de división: MCD(a, b) = MCD(b, a % b).",
            "El caso base detiene la función cuando el divisor es exactamente cero.",
            "Es uno de los algoritmos recursivos más antiguos y eficientes de la computación."
        ]
    },
    13: {
        "caso_real": "Las estaciones meteorológicas de la UTA recopilan temperaturas por segundo. Para reportar el clima diario, se almacena la información en vectores continuos y se extrae el promedio aritmético.",
        "analisis_logico": [
            "Los arreglos unidimensionales (vectores) agrupan elementos contiguos en memoria física.",
            "Se recorren secuencialmente mediante índices indexados desde 0 hasta N-1.",
            "Se acumula la suma de lecturas y se divide entre la cantidad total de elementos."
        ]
    },
    14: {
        "caso_real": "En el sistema de control de accesos de la universidad, se busca si un ID de estudiante se encuentra en la base de datos local pre-cargada para permitir o denegar el paso en los torniquetes.",
        "analisis_logico": [
            "La búsqueda lineal compara el elemento buscado uno a uno con el arreglo.",
            "El proceso finaliza con éxito al encontrar coincidencia, o recorre todo si no existe.",
            "Tiene una complejidad lineal de peor caso O(N)."
        ]
    },
    15: {
        "caso_real": "Las tarjetas gráficas aplican rotaciones y giros de imágenes en 2D transponiendo matrices de píxeles en tiempo real. Esto permite cambiar filas por columnas instantáneamente en la pantalla.",
        "analisis_logico": [
            "Las matrices se modelan en C++ como arreglos bidimensionales con dos índices [fila][columna].",
            "La transposición reubica el elemento en la posición simétrica: B[j][i] = A[i][j].",
            "Requiere dos bucles anidados para recorrer fila por fila y columna por columna."
        ]
    },
    16: {
        "caso_real": "En la transmisión de archivos encriptados en canales seguros, los textos se revierten para dificultar los análisis de intercepción rápidos de piratas informáticos.",
        "analisis_logico": [
            "Las cadenas de texto clásicas de C++ son arreglos de tipo 'char' terminados en '\\0'.",
            "Se calcula la longitud de la cadena y se itera de forma inversa desde N-1 hasta 0.",
            "Permite manipular caracteres individuales mediante índices como cualquier arreglo."
        ]
    },
    17: {
        "caso_real": "Los depuradores del sistema operativo necesitan leer registros específicos del procesador. Usar variables normales es insuficiente; se debe apuntar a la dirección física del chip.",
        "analisis_logico": [
            "Un puntero almacena una dirección hexadecimal de memoria física del hardware.",
            "El operador '&' (dirección de) obtiene la ubicación física de una variable.",
            "El operador '*' (desreferencia) lee o escribe el valor en la dirección almacenada."
        ]
    },
    18: {
        "caso_real": "Los motores de videojuegos 3D renderizan miles de polígonos por segundo. Para optimizar velocidad, recorren los vértices usando aritmética de punteros en lugar de indexación por corchetes.",
        "analisis_logico": [
            "En C++, el nombre de un arreglo representa la dirección del primer elemento.",
            "Sumar 1 a un puntero lo desplaza al siguiente elemento contiguo basándose en su tipo de dato.",
            "Evita cálculos de multiplicación de índices, optimizando los accesos del procesador."
        ]
    },
    19: {
        "caso_real": "Los gestores de cola de reproducción de música dinámica asignan memoria según la cantidad de canciones agregadas. No se puede predefinir un tamaño fijo en el código de forma estática.",
        "analisis_logico": [
            "El operador 'new' solicita memoria física dinámicamente al sistema operativo en el Heap.",
            "Permite definir el tamaño de estructuras de datos durante la ejecución.",
            "Toda memoria reservada con 'new' debe liberarse con 'delete' para evitar memory leaks."
        ]
    },
    20: {
        "caso_real": "Los sistemas operativos gestionan interrupciones físicas de botones mediante callbacks, pasando la dirección de la subrutina del botón como argumento mediante punteros a funciones.",
        "analisis_logico": [
            "Un puntero a función almacena la dirección del código ejecutable en la sección de texto.",
            "Permite llamar a una función dinámicamente en tiempo de ejecución ( callbacks ).",
            "Facilita la modularización extrema y el desarrollo de sistemas orientados a eventos."
        ]
    },
    21: {
        "caso_real": "En el simulador de tránsito de la UTA, cada bus eléctrico debe rastrear su propio nivel de batería y ruta. Modelar esto con variables sueltas causaría caos lógico en el sistema.",
        "analisis_logico": [
            "Las clases definen la plantilla lógica (atributos y métodos) que representará a la entidad.",
            "Los objetos son las instancias reales en memoria creadas a partir de la clase.",
            "Permite organizar la información bajo el paradigma Orientado a Objetos (POO)."
        ]
    },
    22: {
        "caso_real": "En conexiones a bases de datos de LogicWeb, es vital asegurar que la base de datos se conecte al abrir la página y se cierre inmediatamente al salir para evitar saturación de puertos.",
        "analisis_logico": [
            "El constructor se ejecuta automáticamente al instanciar el objeto, ideal para inicializaciones.",
            "El destructor se ejecuta automáticamente cuando el objeto sale de ámbito o es liberado.",
            "Sigue el patrón de diseño RAII para la gestión limpia de recursos de red."
        ]
    },
    23: {
        "caso_real": "El sistema de seguridad de transacciones electrónicas del Banco UTA prohíbe que el saldo de una cuenta sea modificado directamente desde fuera, protegiéndolo de accesos maliciosos.",
        "analisis_logico": [
            "Los atributos sensibles se declaran bajo la sección privada (private).",
            "Los accesos y modificaciones se realizan únicamente mediante métodos públicos getters y setters.",
            "Asegura la encapsulación y la validación de reglas de negocio antes de alterar datos."
        ]
    },
    24: {
        "caso_real": "El sistema de nómina docente de la universidad calcula salarios para profesores titulares, investigadores y técnicos compartiendo datos base pero aplicando fórmulas de cálculo distintas.",
        "analisis_logico": [
            "La herencia permite crear clases derivadas reutilizando atributos de una clase base común.",
            "El polimorfismo permite llamar al método 'calcularSueldo()' de forma genérica.",
            "El uso de métodos virtuales ('virtual') asegura la redefinición correcta en las clases hijas."
        ]
    }
}

def get_explanation_for_line(binary_name: str, line_text: str, line_number: int) -> str:
    """Devuelve la explicación didáctica para una línea de código específica en C++."""
    lt = line_text.strip()
    binary_name = binary_name.lower()
    
    # Explicaciones genéricas de estructura
    if lt.startswith("#include"):
        if "<iostream>" in lt:
            return "Directiva de preprocesamiento que importa la librería estándar 'iostream' para habilitar flujos de entrada y salida (cin y cout)."
        elif "<algorithm>" in lt:
            return "Directiva que importa funciones algorítmicas altamente optimizadas de la STL, como std::sort para ordenar arreglos."
        return "Directiva de preprocesamiento para importar librerías estándar en C++."
    elif lt.startswith("using namespace std;"):
        return "Espacio de nombres estándar. Evita tener que escribir 'std::' antes de cin, cout, endl, etc., simplificando la escritura de código."
    elif "int main()" in lt:
        return "Punto de entrada obligatorio de todo ejecutable C++ nativo. La ejecución del programa arranca desde aquí."
    elif lt == "{" or lt == "}":
        return "Llave de apertura o cierre que delimita el bloque o ámbito de ejecución."
    elif lt.startswith("return 0;"):
        return "Instrucción de retorno. Indica al sistema operativo que la ejecución finalizó correctamente (código de salida 0)."
    elif lt.startswith("return 1;"):
        return "Instrucción de retorno de error. Indica que el programa finalizó con fallas (código de salida 1)."
        
    # Explicaciones específicas por tipo de ejecutable/módulo
    if "factorial" in binary_name:
        if "int n;" in lt:
            return "Declara una variable entera firmada de 32 bits para almacenar la entrada numérica del usuario."
        elif "cin >> n" in lt:
            return "Lee el valor ingresado por teclado (stdin) y lo asigna a la variable 'n'. Si el valor ingresado no es entero, el flujo se marca como inválido."
        elif "n < 0" in lt:
            return "Condición de validación: Verifica si el número es negativo, ya que matemáticamente el factorial de un número negativo no existe."
        elif "int fact = 1;" in lt:
            return "Inicializa el acumulador multiplicativo en 1. Si fuera 0, cualquier multiplicación acumulada daría 0."
        elif "for (int i = 1; i <= n; i++)" in lt:
            return "Bucle for que inicializa 'i' en 1 y se repite mientras 'i' sea menor o igual a 'n', incrementando 'i' en 1 en cada iteración."
        elif "fact *= i;" in lt:
            return "Operación de asignación compuesta (fact = fact * i). Nota: Si 'n' supera 12, esta multiplicación desbordará el límite físico del tipo 'int' (32 bits con signo)."
        elif "Resultado:" in lt:
            return "Imprime el resultado final formateado en la salida estándar (stdout) de la consola."
            
    elif "bisiesto" in binary_name:
        if "int year;" in lt:
            return "Declara una variable entera firmada de 32 bits para guardar el año a evaluar."
        elif "cin >> year" in lt:
            return "Lee el año ingresado desde la entrada estándar del sistema."
        elif "year % 4 == 0" in lt:
            return "Evalúa la condición lógica de año bisiesto combinando operadores relacionales y operadores lógicos AND (&&) y OR (||)."
        elif "BISIESTO" in lt and "NO BISIESTO" not in lt:
            return "Línea que se ejecuta si el año cumple con las condiciones lógicas evaluadas por el 'if'."
        elif "NO BISIESTO" in lt:
            return "Línea que se ejecuta en el bloque 'else' si el año no cumplió las condiciones requeridas."
                
    elif "primo" in binary_name:
        if "int n;" in lt:
            return "Declara la variable de entrada para verificar la primalidad."
        elif "cin >> n" in lt:
            return "Lee el número ingresado por el teclado."
        elif "n <= 1" in lt:
            return "Valida si el número es menor o igual a 1 (0, 1 o negativos no son primos por definición)."
        elif "bool es_primo = true;" in lt:
            return "Declara una bandera booleana inicializada en verdadero, asumiendo temporalmente que el número es primo."
        elif "i * i <= n" in lt:
            return "Optimización matemática fundamental: en lugar de buscar divisores hasta N-1, se detiene en √N, reduciendo drásticamente la complejidad."
        elif "n % i == 0" in lt:
            return "Verifica si el residuo de la división es cero. De ser así, se encontró un divisor."
        elif "es_primo = false;" in lt:
            return "Marca la bandera como falsa al encontrar un divisor, demostrando que es un número compuesto."
        elif "break;" in lt:
            return "Interrumpe el bucle de inmediato. No hace falta seguir buscando otros divisores si ya encontramos uno."
        elif "es_primo" in lt:
            return "Evalúa el estado final de la bandera para imprimir el veredicto en consola."
            
    elif "ordenar" in binary_name:
        if "int a, b, c;" in lt:
            return "Declara las tres variables enteras destinadas a almacenar las tres lecturas de entrada."
        elif "cin >> a >> b >> c" in lt:
            return "Lee secuencialmente las tres variables de entrada separadas por espacio."
        elif "int arr[3]" in lt:
            return "Inicializa un arreglo estático de 3 posiciones indexadas de 0 a 2 para almacenar los elementos."
        elif "sort(arr, arr + 3);" in lt:
            return "Invoca la función de biblioteca estándar sort para ordenar el arreglo en orden ascendente."
        elif "Numeros ordenados" in lt:
            return "Imprime en consola los elementos ordenados accediendo a los índices 0, 1 y 2 del arreglo."
            
    return "Instrucción C++ estándar que realiza operaciones y control lógico."

def dar_formato_color_cpp(text: str) -> str:
    """Aplica formato HTML de resaltado de sintaxis a las palabras clave de C++."""
    keywords = {
        "#include": '<span class="text-danger">#include</span>',
        "using namespace": '<span class="text-danger">using namespace</span>',
        "int ": '<span class="text-warning">int </span>',
        "bool ": '<span class="text-warning">bool </span>',
        "float ": '<span class="text-warning">float </span>',
        "double ": '<span class="text-warning">double </span>',
        "char ": '<span class="text-warning">char </span>',
        "void ": '<span class="text-warning">void </span>',
        "if": '<span class="text-danger">if</span>',
        "else": '<span class="text-danger">else</span>',
        "for": '<span class="text-danger">for</span>',
        "while": '<span class="text-danger">while</span>',
        "do": '<span class="text-danger">do</span>',
        "switch": '<span class="text-danger">switch</span>',
        "case": '<span class="text-danger">case</span>',
        "break;": '<span class="text-danger">break;</span>',
        "return": '<span class="text-danger">return</span>',
        "sort": '<span class="text-info">sort</span>',
        "cout": '<span class="text-info">cout</span>',
        "cin": '<span class="text-info">cin</span>',
        "cerr": '<span class="text-info">cerr</span>',
        "endl": '<span class="text-info">endl</span>',
        "std::": '<span class="text-muted">std::</span>',
    }
    
    formatted = text
    for key, repl in keywords.items():
        formatted = formatted.replace(key, repl)
        
    return formatted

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

    # Obtener o generar guía didáctica
    guia = GUIAS_ESTUDIO.get(ejercicio_id)
    if not guia:
        # Fallback por defecto si la ID no está en el catálogo extendido
        guia = {
            "caso_real": ejercicio.descripcion_caso_real,
            "analisis_logico": [
                "Analice la estructura del algoritmo para resolver el caso de negocio.",
                "Revise el pseudocódigo para comprender el flujo antes de compilar en C++.",
                "Compruebe las condiciones límite y los rangos de entrada en el Juez Online."
            ]
        }

    # Generar explicaciones dinámicas de líneas de código C++
    lineas_codigo = []
    binario = ejercicio.ruta_binario_cpp
    if ejercicio.codigo_fuente_cpp:
        for idx, linea in enumerate(ejercicio.codigo_fuente_cpp.splitlines(), 1):
            explicacion = get_explanation_for_line(binario, linea, idx)
            linea_escapada = linea.replace("<", "&lt;").replace(">", "&gt;")
            linea_html = dar_formato_color_cpp(linea_escapada)
            lineas_codigo.append({
                "number": idx,
                "html_content": linea_html,
                "explanation": explicacion
            })

    return render_template(
        'solved/solved.html',
        ejercicio=ejercicio,
        guia=guia,
        lineas_codigo=lineas_codigo
    )
