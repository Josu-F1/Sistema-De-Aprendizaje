# LogicWeb UTA — Sistema de Aprendizaje de C++

¡Bienvenido a **LogicWeb UTA**! Este proyecto es una plataforma interactiva y educativa diseñada para facilitar la enseñanza y el aprendizaje del lenguaje de programación **C++** a través de retos prácticos y estructurados, basados en el libro guía de Francisco Martínez. 

La aplicación cuenta con un **Juez en Línea (Online Judge) local** integrado que se encarga de compilar, ejecutar y evaluar dinámicamente los códigos fuente de C++ entregados por los estudiantes, proporcionando feedback instantáneo (AC, WA, RE, TLE).

---

## 🚀 Características Principales

*   **Arquitectura Limpia (Hexagonal / Clean Architecture)**: El código del backend está estrictamente separado en capas limpias que facilitan el mantenimiento y escalado del sistema:
    *   **Dominio (`app/domain`)**: Entidades puras y lógica de negocio libre de dependencias (Modelos de `Usuario`, `Ejercicio`, `Intento`).
    *   **Aplicación (`app/application`)**: Casos de uso específicos de la app que orquestan el flujo de datos y conectan el dominio con la infraestructura.
    *   **Infraestructura (`app/infrastructure`)**: Implementaciones técnicas concretas. Incluye la base de datos relacional SQLite (vía SQLAlchemy ORM), las rutas web (Blueprints de Flask), y el compilador/juez local (`cpp_runner.py`).
*   **Workspace Interactivo**: Interfaz enriquecida donde el estudiante puede ver la descripción académica del reto, su pseudocódigo asociado, diagramas estructurados y un panel de envío de pruebas en tiempo real.
*   **Siembra Automática (Seeding)**: En el primer arranque, la aplicación inicializa la base de datos SQLite y carga automáticamente los **24 retos académicos** junto con sus descripciones y códigos base de C++ desde la carpeta `cpp_modules/src`.
*   **Dashboard de Reportes**: Visualización gráfica y detallada del progreso de los alumnos, incluyendo estadísticas de aciertos y tasa de éxito por unidad.

---

## 📚 Estructura de Unidades y Retos Académicos

El sistema cuenta con **24 retos interactivos** organizados en 6 unidades temáticas progresivas:

| Unidad | Título | Retos Incluidos |
| :--- | :--- | :--- |
| **Unidad 1** | Introducción, E/S y Expresiones | Reto #1: Hola Mundo, Reto #2: Aritmética Básica, Reto #3: Conversión de Temperatura, Reto #4: Área del Círculo |
| **Unidad 2** | Estructuras de Control | Reto #5: Mayor de Edad, Reto #6: Menú de Operaciones, Reto #7: Sumatoria N primeros, Reto #8: Validar Clave |
| **Unidad 3** | Tipos de Datos Estructurados | Reto #9: Suma de Vector, Reto #10: Máximo del Vector, Reto #11: Texto Invertido, Reto #12: Registro Usuario |
| **Unidad 4** | Modularización con Funciones | Reto #13: Factorial con Función, Reto #14: Intercambio (Swap), Reto #15: Área Modular, Reto #16: IVA por Defecto |
| **Unidad 5** | Punteros y Gestión Dinámica | Reto #17: Dirección Física, Reto #18: Aritmética Punteros, Reto #19: Entero Dinámico, Reto #20: Arreglo Dinámico N |
| **Unidad 6** | Recursividad y Flujos de Datos | Reto #21: Fibonacci Recursivo, Reto #22: Búsqueda Binaria, Reto #23: Escritura en Archivo, Reto #24: Lectura de Archivo |

---

## 🛠️ Requisitos del Sistema

Para ejecutar este proyecto de forma local necesitarás:
1.  **Python 3.8+** (se recomienda Python 3.10 o posterior).
2.  **Compilador de C++ (`g++`)**: Requerido por el Juez en Línea para compilar y ejecutar los retos del estudiante de forma dinámica. Asegúrate de tener `g++` configurado en las variables de entorno de tu sistema (PATH).
    *   *En Windows*: Puedes instalarlo mediante MinGW-w64, MSYS2 o a través de las herramientas de Visual Studio.
    *   *En macOS*: `xcode-select --install`.
    *   *En Linux*: `sudo apt install build-essential`.

---

## 💻 Instalación y Ejecución

Sigue estos sencillos pasos desde la consola de comandos de tu sistema operativo (ej. PowerShell en Windows, Terminal en macOS/Linux):

### 1. Clonar el repositorio
Si aún no has clonado el repositorio:
```bash
git clone https://github.com/Josu-F1/Sistema-De-Aprendizaje.git
cd Sistema-De-Aprendizaje
```

### 2. Crear y activar el entorno virtual de Python
*   **En Windows (PowerShell)**:
    ```powershell
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    ```
*   **En macOS/Linux**:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    ```

### 3. Instalar las dependencias del proyecto
Instala todas las librerías necesarias especificadas en el archivo `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 4. Ejecutar el servidor web
Inicia la aplicación ejecutando el archivo principal:
```bash
python run.py
```

Al iniciar, la consola te mostrará los siguientes logs de inicialización indicando que la base de datos se ha creado y sembrado exitosamente:
```text
[*] LogicWeb UTA iniciado en: http://localhost:5000
[*] Carpeta Raíz del Servidor: C:\Users\...\SistemaDeAprendizaje
[+] Se sembraron los 24 ejercicios académicos del libro en la base de datos.
```

Abre tu navegador de preferencia y entra a: **[http://localhost:5000](http://localhost:5000)**

---

## 📂 Arquitectura del Directorio

```text
SistemaDeAprendizaje/
│
├── app/                        # Carpeta principal de la aplicación
│   ├── domain/                 # Entidades y lógica del dominio (puras)
│   ├── application/            # Casos de uso (autenticación, ejercicios, reportes)
│   └── infrastructure/         # Base de datos (SQLite/SQLAlchemy), rutas Flask y servicios
│       ├── database/           # Modelos de bases de datos
│       ├── web/                # Controladores / Blueprints web (rutas Flask)
│       └── services/           # Compilador y Juez Online (cpp_runner.py)
│
├── cpp_modules/                # Módulos en C++
│   └── src/                    # Códigos C++ fuente para sembrar base de datos
│
├── logicweb_uta.sqlite         # Base de datos SQLite (se genera automáticamente)
├── requirements.txt            # Dependencias del proyecto
├── config.py                   # Archivo de configuración general de Flask
├── run.py                      # Punto de entrada de la aplicación
└── README.md                   # Documentación oficial del proyecto
```

---

## ✍️ Licencia y Créditos
Desarrollado para la **Universidad Técnica de Ambato (UTA)** como herramienta de apoyo didáctico en programación estructurada y orientada a objetos en C++. Los ejercicios están inspirados en la bibliografía de Francisco Martínez.
