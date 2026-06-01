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
        "caso_real": "En el desarrollo de software, el primer paso es asegurar que el entorno de desarrollo y la salida básica funcionen. Un 'Hola Mundo' personalizado confirma que la comunicación con el monitor es correcta.",
        "analisis_logico": ["Uso de #include <iostream>", "Uso de cout para salida", "Estructura básica de main()"]
    },
    2: {
        "caso_real": "Cualquier sistema contable requiere realizar cálculos básicos como sumas, restas y promedios. Entender los operadores aritméticos es la base de cualquier lógica financiera.",
        "analisis_logico": ["Operadores +, -, *, /", "Precedencia de operaciones", "Uso de variables tipo double"]
    },
    3: {
        "caso_real": "Sistemas climáticos internacionales requieren convertir escalas térmicas (Celsius a Fahrenheit) constantemente. Una fórmula mal escrita puede dar alertas volcánicas erróneas.",
        "analisis_logico": ["Uso de constantes", "Fórmulas matemáticas en código", "Entrada de datos con cin"]
    },
    4: {
        "caso_real": "En ingeniería civil, calcular el área de secciones circulares para tuberías es vital. El uso de precisiones matemáticas (como PI) evita colapsos por presión mal calculada.",
        "analisis_logico": ["Biblioteca <cmath>", "Uso de constantes simbólicas", "Salida con precisión decimal"]
    },
    5: {
        "caso_real": "Sistemas de validación de acceso verifican si un usuario tiene la edad legal. Una estructura condicional decide si permitir o denegar el acceso a un servicio.",
        "analisis_logico": ["Estructura if-else", "Operadores relacionales (>=)", "Salida condicional de mensajes"]
    },
    6: {
        "caso_real": "Las terminales de punto de venta (POS) usan menús para seleccionar productos. Un switch-case permite procesar la selección del cliente de forma rápida y limpia.",
        "analisis_logico": ["Estructura switch", "Uso de break", "Etiqueta default para errores"]
    },
    7: {
        "caso_real": "El cálculo de acumulados (como el total de una compra o una sumatoria estadística) requiere recorrer rangos numéricos. El bucle for es la herramienta ideal.",
        "analisis_logico": ["Ciclo for", "Variable acumuladora", "Contadores de iteración"]
    },
    8: {
        "caso_real": "Sistemas de seguridad requieren que el usuario ingrese una contraseña válida. Un bucle do-while garantiza que el usuario sea consultado al menos una vez.",
        "analisis_logico": ["Ciclo do-while", "Validación de entrada", "Condiciones de salida de bucle"]
    },
    9: {
        "caso_real": "Procesar listas de precios o de sensores requiere almacenar muchos datos. Un vector permite agruparlos y procesarlos en bloque con un solo ciclo.",
        "analisis_logico": ["Declaración de arreglos", "Acceso por índice", "Recorrido de vectores con for"]
    },
    10: {
        "caso_real": "En análisis de datos, encontrar el valor crítico (máximo) de una serie es fundamental para detectar fallas o picos de demanda eléctrica.",
        "analisis_logico": ["Comparación secuencial", "Inicialización del máximo", "Algoritmo de búsqueda lineal"]
    },
    11: {
        "caso_real": "El procesamiento de nombres y textos en C++ usa la clase string. Invertir una cadena es un ejercicio clásico de lógica para entender cómo se mapea el texto en memoria.",
        "analisis_logico": ["Biblioteca <string>", "Método .length()", "Acceso a caracteres individuales"]
    },
    12: {
        "caso_real": "Registrar un usuario requiere nombre, edad y correo. Una estructura (struct) permite empaquetar estos datos heterogéneos como una sola entidad.",
        "analisis_logico": ["Definición de struct", "Miembros de la estructura", "Operador punto (.)"]
    },
    13: {
        "caso_real": "En combinatoria y probabilidad, el factorial es recurrente. Crear una función específica permite reutilizar este cálculo en cualquier parte de un proyecto grande.",
        "analisis_logico": ["Definición de funciones", "Paso de parámetros por valor", "Sentencia return"]
    },
    14: {
        "caso_real": "Intercambiar dos variables es vital en algoritmos de ordenamiento. Usar el paso por referencia evita crear copias innecesarias y modifica los valores originales.",
        "analisis_logico": ["Paso por referencia (&)", "Variables auxiliares", "Ámbito de la función"]
    },
    15: {
        "caso_real": "Un sistema gráfico puede calcular áreas de distintas formas (cuadrados o círculos). La sobrecarga permite usar el mismo nombre de función para lógicas distintas.",
        "analisis_logico": ["Sobrecarga de funciones", "Diferenciación por parámetros", "Reutilización de nombres"]
    },
    16: {
        "caso_real": "En simulaciones físicas, a veces se usan valores por defecto (como la gravedad terrestre) a menos que el usuario especifique lo contrario.",
        "analisis_logico": ["Parámetros por defecto", "Reglas de posición de argumentos", "Simplificación de llamadas"]
    },
    17: {
        "caso_real": "Los sistemas operativos gestionan memoria física. Un puntero nos permite ver dónde reside un dato en el hardware real.",
        "analisis_logico": ["Operador de dirección (&)", "Punteros y tipos", "Lectura de direcciones HEX"]
    },
    18: {
        "caso_real": "Desplazarse por una lista de datos en memoria es más rápido sumando direcciones que usando índices. Es la base de los sistemas de alto rendimiento.",
        "analisis_logico": ["Aritmética de punteros", "Relación arreglo-puntero", "Desplazamiento binario"]
    },
    19: {
        "caso_real": "Si no sabemos cuánta memoria necesitaremos hasta que el usuario la pida, usamos el montón (Heap). Reservar una variable dinámicamente es el primer paso.",
        "analisis_logico": ["Operador new", "Punteros al montón", "Operador delete"]
    },
    20: {
        "caso_real": "Procesar archivos de tamaño desconocido requiere arreglos dinámicos. Esto evita desperdiciar RAM o quedarse corto de espacio.",
        "analisis_logico": ["Asignación dinámica de arreglos", "Uso de delete[]", "Prevención de memory leaks"]
    },
    21: {
        "caso_real": "La naturaleza sigue patrones recursivos (como conejos o plantas). Fibonacci es el ejemplo clásico de cómo un problema se define por sus pasos anteriores.",
        "analisis_logico": ["Definición recursiva", "Caso base", "Caso inductivo"]
    },
    22: {
        "caso_real": "Buscar un dato en un millón es lento si es lineal. La búsqueda binaria (recursiva) divide la carga a la mitad en cada paso, siendo ultra eficiente.",
        "analisis_logico": ["Divide y vencerás", "Recursión con rangos", "Complejidad logarítmica"]
    },
    23: {
        "caso_real": "Los logs de un servidor deben guardarse en un archivo para análisis posterior. Escribir datos persistentes asegura que la información no se pierda al apagar el equipo.",
        "analisis_logico": ["Biblioteca <fstream>", "Objeto ofstream", "Cierre de archivos .close()"]
    },
    24: {
        "caso_real": "Analizar registros bancarios o climáticos guardados en texto requiere flujos de entrada. Leer hasta el final del archivo es un patrón vital de procesamiento.",
        "analisis_logico": ["Objeto ifstream", "Bucle de lectura eof()", "Manejo de estados de flujo"]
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
    if "hola" in binary_name:
        if 'cout << "Hola a todos"' in lt or 'cout<<' in lt:
            return "Envía la cadena de caracteres 'Hola a todos' al flujo de salida estándar (cout) seguido de un salto de línea (endl)."
            
    elif "aritmetica" in binary_name:
        if "double a, b;" in lt:
            return "Declara dos variables reales de doble precisión ('a' y 'b') para almacenar los números de entrada."
        elif "cin >> a >> b;" in lt:
            return "Lee dos valores numéricos ingresados por el usuario y los guarda en las variables 'a' y 'b'."
        elif "Suma:" in lt:
            return "Calcula la suma de 'a' y 'b' y la muestra en la salida estándar."
        elif "Resta:" in lt:
            return "Calcula la resta de 'a' y 'b' y la muestra."
        elif "Producto:" in lt:
            return "Calcula el producto de 'a' y 'b' y lo muestra."
        elif "if (b != 0)" in lt:
            return "Verifica que el divisor 'b' no sea cero antes de realizar la división para evitar fallos de ejecución."
        elif "Division:" in lt:
            return "Calcula la división real de 'a' entre 'b' y muestra el resultado."
            
    elif "felsius_f" in binary_name:
        if "double celsius;" in lt:
            return "Declara la variable real 'celsius' para almacenar los grados centígrados ingresados."
        elif "fahrenheit =" in lt:
            return "Aplica la fórmula matemática para convertir Celsius a Fahrenheit: (Celsius * 9/5) + 32."
        elif "Fahrenheit:" in lt:
            return "Muestra la temperatura convertida a Fahrenheit en la consola."
            
    elif "circulo" in binary_name:
        if "double radio;" in lt:
            return "Declara la variable 'radio' para guardar el radio del círculo ingresado."
        elif "M_PI" in lt:
            return "Calcula el área usando M_PI (definida en <cmath>) y el radio al cuadrado."
            
    elif "mayor_edad" in binary_name:
        if "int edad;" in lt:
            return "Declara una variable entera para guardar la edad ingresada."
        elif "edad >= 18" in lt:
            return "Evalúa la condición: si el usuario es mayor o igual a 18 años."
        elif "Mayor de edad" in lt:
            return "Línea que se ejecuta si se cumple la condición de mayoría de edad."
        elif "Menor de edad" in lt:
            return "Línea que se ejecuta en el bloque 'else' si el usuario tiene menos de 18 años."
            
    elif "menu" in binary_name:
        if "switch (opcion)" in lt:
            return "Estructura de control switch para ejecutar diferentes bloques basados en el valor de la opción elegida."
        elif "case 1:" in lt:
            return "Se ejecuta si el usuario selecciona la opción 1 (Suma)."
        elif "case 2:" in lt:
            return "Se ejecuta si el usuario selecciona la opción 2 (Resta)."
        elif "case 3:" in lt:
            return "Se ejecuta si el usuario selecciona la opción 3 (Multiplicación)."
        elif "default:" in lt:
            return "Se ejecuta si la opción introducida es inválida (cualquier valor que no sea 1, 2 o 3)."
            
    elif "sumatoria" in binary_name:
        if "int suma = 0;" in lt:
            return "Declara e inicializa la variable acumuladora 'suma' en cero."
        elif "for (" in lt:
            return "Ciclo for para iterar desde 1 hasta el número N de forma consecutiva."
        elif "suma += i;" in lt:
            return "Suma el valor actual del contador 'i' al acumulador de forma aditiva."
            
    elif "pide_clave" in binary_name:
        if "do {" in lt:
            return "Inicio de un ciclo do-while que garantiza que el bloque interno se ejecute al menos una vez."
        elif "while (clave != 1234)" in lt:
            return "Repite el bucle mientras la clave ingresada sea diferente de la clave correcta (1234)."
            
    elif "vector_suma" in binary_name:
        if "int v[5];" in lt:
            return "Declara un vector estático de 5 enteros indexados de 0 a 4."
        elif "suma += v[i];" in lt:
            return "Suma el elemento del vector en la posición 'i' al acumulador 'suma'."
            
    elif "vector_max" in binary_name:
        if "int maximo = v[0];" in lt:
            return "Inicializa la variable 'maximo' con el primer elemento del vector como punto de partida."
        elif "v[i] > maximo" in lt:
            return "Condición que evalúa si el elemento actual en el recorrido del vector es mayor al máximo temporal."
        elif "maximo = v[i];" in lt:
            return "Actualiza el máximo con el elemento mayor encontrado."
            
    elif "texto_reves" in binary_name:
        if "string s;" in lt:
            return "Declara un string para almacenar la palabra ingresada."
        elif "s.length() - 1" in lt:
            return "Bucle que inicia en la última posición (longitud - 1) y decrece hasta la posición 0."
        elif "cout << s[i]" in lt:
            return "Imprime el carácter individual en la posición 'i', mostrando la palabra al revés."
            
    elif "struct_usuario" in binary_name:
        if "struct Persona" in lt:
            return "Define una estructura personalizada llamada 'Persona' con campos heterogéneos."
        elif "Persona p;" in lt:
            return "Instancia la variable 'p' del tipo de la estructura Persona."
        elif "p.nombre" in lt and "cin" in lt:
            return "Lee los campos nombre y edad del usuario directamente a la estructura."
            
    elif "func_factorial" in binary_name:
        if "int factorial(int n)" in lt:
            return "Declara la función 'factorial' que toma un entero N y devuelve su factorial calculado."
            
    elif "func_swap" in binary_name:
        if "int &a, int &b" in lt:
            return "La función recibe los parámetros por referencia (con '&'), permitiendo modificar las variables originales."
        elif "int aux = a;" in lt:
            return "Almacena temporalmente el valor de 'a' en la variable temporal 'aux' para el intercambio."
            
    elif "func_area" in binary_name:
        if "calcularArea" in lt and "double" in lt:
            return "Define la función modular calcularArea que calcula y retorna el producto de la base y altura."
            
    elif "func_defecto" in binary_name:
        if "double iva = 0.15" in lt:
            return "Define un parámetro por defecto 'iva' con valor inicial del 15% (0.15)."
            
    elif "punt_dir" in binary_name:
        if "int *p = &x;" in lt:
            return "Declara el puntero a entero 'p' y le asigna la dirección física de la variable 'x' usando el operador '&'."
        elif "Direccion:" in lt:
            return "Muestra la dirección de memoria hexadecimal apuntada por el puntero 'p'."
            
    elif "punt_aritmetica" in binary_name:
        if "int *p = v;" in lt:
            return "Apunta el puntero al inicio del vector (el nombre del vector es equivalente a su dirección inicial)."
        elif "*(p + i)" in lt:
            return "Usa aritmética de punteros para desreferenciar el elemento i-ésimo del vector: *(p + i)."
            
    elif "punt_dinamico" in binary_name:
        if "new int" in lt:
            return "Reserva memoria en el montón (Heap) para albergar un entero de forma dinámica."
        elif "delete p;" in lt:
            return "Libera la memoria dinámica reservada en el Heap para evitar fugas de memoria."
            
    elif "punt_arreglo" in binary_name:
        if "new int[n]" in lt:
            return "Reserva memoria dinámica en el montón para un arreglo de tamaño 'n' definido por el usuario."
        elif "delete[] p;" in lt:
            return "Libera la memoria dinámica del arreglo completo utilizando corchetes de liberación."
            
    elif "rec_fibo" in binary_name:
        if "fibo(int n)" in lt:
            return "Función recursiva para calcular la sucesión de Fibonacci."
        elif "n < 2" in lt:
            return "Caso base: si N es 0 o 1, retorna N sin realizar llamadas recursivas."
        elif "fibo(n - 1) + fibo(n - 2)" in lt:
            return "Caso inductivo: se autoinvoca para sumar los dos elementos anteriores de la sucesión."
            
    elif "rec_busqueda" in binary_name:
        if "busqueda_rec" in lt:
            return "Función recursiva para realizar búsqueda binaria en un vector ordenado."
        elif "ini > fin" in lt:
            return "Caso base de fallo: si los límites se cruzan, el elemento no existe en el vector (-1)."
        elif "medio = (ini + fin)" in lt:
            return "Determina el elemento central del vector para dividir la búsqueda en dos mitades."
            
    elif "file_escribir" in binary_name:
        if "ofstream" in lt:
            return "Instancia un flujo de salida a archivo para crear y escribir datos en 'salida.txt'."
        elif "archivo.close();" in lt:
            return "Cierra el archivo para vaciar el buffer e indicar al sistema operativo la liberación del fichero."
            
    elif "file_leer" in binary_name:
        if "ifstream" in lt:
            return "Instancia un flujo de entrada para abrir y leer el archivo 'entrada.txt'."
        elif "getline(archivo" in lt:
            return "Lee el archivo línea a línea guardando cada línea de texto en la variable 'linea'."
            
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
