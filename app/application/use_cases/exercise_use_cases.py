"""
Casos de Uso de Ejercicios - LogicWeb UTA
Orquesta la recuperación de ejercicios algorítmicos y el flujo de ejecución interactivo Flask <-> C++.
"""

import time
import math
from typing import List, Optional, Dict, Any
from app.domain.entities import Ejercicio, Intento, Feedback
from app.domain.exceptions import EjercicioNoEncontrado, IntentoInvalido
from app.application.interfaces.repositories import EjercicioRepository, IntentoRepository
from app.application.interfaces.runner import CppRunnerInterface

class ObtenerEjerciciosUseCase:
    def __init__(self, ejercicio_repository: EjercicioRepository):
        self.ejercicio_repository = ejercicio_repository

    def ejecutar(self) -> List[Ejercicio]:
        return self.ejercicio_repository.obtener_todos()


class ObtenerEjercicioPorIdUseCase:
    def __init__(self, ejercicio_repository: EjercicioRepository):
        self.ejercicio_repository = ejercicio_repository

    def ejecutar(self, ejercicio_id: int) -> Ejercicio:
        ejercicio = self.ejercicio_repository.obtener_por_id(ejercicio_id)
        if not ejercicio:
            raise EjercicioNoEncontrado(ejercicio_id)
        return ejercicio


class EjecutarEjercicioUseCase:
    def __init__(
        self,
        ejercicio_repository: EjercicioRepository,
        intento_repository: IntentoRepository,
        cpp_runner: CppRunnerInterface
    ):
        self.ejercicio_repository = ejercicio_repository
        self.intento_repository = intento_repository
        self.cpp_runner = cpp_runner

    def ejecutar(self, usuario_id: int, ejercicio_id: int, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orquesta la ejecución interactiva:
        1. Valida el ejercicio y las entradas en Python.
        2. Invoca al ejecutor C++ mediante subprocesos.
        3. Compara el resultado obtenido con la lógica esperada (Decisión AC vs WA).
        4. Genera feedback gamificado y persiste el intento en la base de datos sqlite.
        """
        ejercicio = self.ejercicio_repository.obtener_por_id(ejercicio_id)
        if not ejercicio:
            raise EjercicioNoEncontrado(ejercicio_id)

        # 1. Validaciones de entrada preventivas
        self._validar_entradas(ejercicio_id, inputs)

        # 2. Ejecutar C++ a través de la infraestructura
        # Capturamos excepciones de infraestructura (como TLE o RE) y las mapeamos a estados del Online Judge
        inicio_tiempo = time.perf_counter()
        
        try:
            resultado_runner = self.cpp_runner.ejecutar(ejercicio.ruta_binario_cpp, inputs)
            salida = resultado_runner["salida"].strip()
            error_msg = resultado_runner["error"].strip()
            estado_oj = resultado_runner["estado_oj"]
            
            # Si el runner no devolvió un error específico (TLE o RE), evaluamos la exactitud del resultado (AC vs WA)
            if estado_oj == "AC":
                es_correcto = self._evaluar_resultado_matematico(ejercicio_id, inputs, salida)
                if not es_correcto:
                    estado_oj = "WA"  # Wrong Answer (el resultado del C++ es lógicamente incorrecto o se desbordó)
            else:
                salida = error_msg if error_msg else "Ocurrió un error en ejecución (RE)."

        except Exception as e:
            # Fallback en caso de que ocurra un error no controlado en infraestructura
            salida = ""
            error_msg = str(e)
            estado_oj = "RE"

        fin_tiempo = time.perf_counter()
        tiempo_ejecucion = fin_tiempo - inicio_tiempo

        # 3. Guardar el intento del estudiante en la base de datos
        intento = Intento(
            id=None,
            usuario_id=usuario_id,
            ejercicio_id=ejercicio_id,
            datos_ingresados=inputs,
            resultado_obtenido=salida,
            estado_oj=estado_oj
        )
        self.intento_repository.guardar(intento)

        # 4. Generar la retroalimentación didáctica basada en las entidades del Dominio
        feedback = Feedback.generar(estado_oj, salida, ejercicio_id, inputs)

        return {
            "intento_id": intento.id,
            "estado_oj": estado_oj,
            "salida": salida,
            "tiempo_ejecucion": round(tiempo_ejecucion, 4),
            "feedback": {
                "titulo": feedback.titulo,
                "color_clase": feedback.color_clase,
                "recomendaciones": feedback.recomendaciones
            }
        }

    def _validar_entradas(self, ejercicio_id: int, inputs: Dict[str, Any]) -> None:
        """Valida que los campos requeridos estén presentes y en formatos correctos en el backend."""
        if ejercicio_id == 1:  # Factorial
            if "n" not in inputs or inputs["n"] == "":
                raise IntentoInvalido("El número 'n' es requerido.")
            try:
                n = int(inputs["n"])
            except ValueError:
                raise IntentoInvalido("El valor ingresado para 'n' debe ser un número entero.")
                
        elif ejercicio_id == 2:  # Año Bisiesto
            if "year" not in inputs or inputs["year"] == "":
                raise IntentoInvalido("El año es requerido.")
            try:
                year = int(inputs["year"])
            except ValueError:
                raise IntentoInvalido("El año ingresado debe ser un número entero.")
                
        elif ejercicio_id == 3:  # Verificador de Primos
            if "number" not in inputs or inputs["number"] == "":
                raise IntentoInvalido("El número a verificar es requerido.")
            try:
                number = int(inputs["number"])
            except ValueError:
                raise IntentoInvalido("El valor debe ser un número entero.")
                
        elif ejercicio_id == 4:  # Ordenamiento de 3 números
            for campo in ["a", "b", "c"]:
                if campo not in inputs or inputs[campo] == "":
                    raise IntentoInvalido(f"El número '{campo}' es requerido.")
                try:
                    int(inputs[campo])
                except ValueError:
                    raise IntentoInvalido(f"El valor de '{campo}' debe ser un número entero.")

    def _evaluar_resultado_matematico(self, ejercicio_id: int, inputs: Dict[str, Any], salida: str) -> bool:
        """
        Evalúa matemáticamente si la salida producida por el programa C++ es correcta.
        Detecta desbordamientos y errores de lógica.
        """
        try:
            if ejercicio_id == 1:  # Factorial
                n = int(inputs["n"])
                if n < 0:
                    # En C++, si calcula -1 o algo similar, es lógicamente incorrecto según el dominio real (factorial de negativos no definido)
                    return False
                
                # Calcular factorial matemático real
                factorial_esperado = math.factorial(n)
                
                # Buscar números en la salida del binario C++
                # El binario C++ puede imprimir "El factorial de X es Y" o solo "Y"
                # Extraemos el último número o el número de la respuesta
                palabras = salida.split()
                numeros_en_salida = []
                for p in palabras:
                    # Limpiar caracteres no numéricos
                    limpio = "".join(c for c in p if c.isdigit() or c == '-')
                    if limpio:
                        try:
                            numeros_en_salida.append(int(limpio))
                        except ValueError:
                            pass
                
                if not numeros_en_salida:
                    return False
                
                # El resultado obtenido de C++
                resultado_cpp = numeros_en_salida[-1]
                return resultado_cpp == factorial_esperado

            elif ejercicio_id == 2:  # Año Bisiesto
                year = int(inputs["year"])
                # Lógica matemática real para año bisiesto
                es_bisiesto_real = (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)
                
                salida_upper = salida.upper()
                if es_bisiesto_real:
                    return "BISIESTO" in salida_upper and "NO BISIESTO" not in salida_upper
                else:
                    return "NO BISIESTO" in salida_upper or "NO ES BISIESTO" in salida_upper

            elif ejercicio_id == 3:  # Verificador de Primos
                number = int(inputs["number"])
                # Lógica matemática real para primos
                es_primo_real = True
                if number <= 1:
                    es_primo_real = False
                else:
                    for i in range(2, int(math.isqrt(number)) + 1):
                        if number % i == 0:
                            es_primo_real = False
                            break
                            
                salida_upper = salida.upper()
                if es_primo_real:
                    return "PRIMO" in salida_upper and "NO PRIMO" not in salida_upper
                else:
                    return "NO PRIMO" in salida_upper or "NO ES PRIMO" in salida_upper

            elif ejercicio_id == 4:  # Ordenar 3 números
                a = int(inputs["a"])
                b = int(inputs["b"])
                c = int(inputs["c"])
                
                lista_esperada = sorted([a, b, c])
                
                # Extraer todos los números de la salida de C++
                numeros_en_salida = []
                for p in salida.split():
                    limpio = "".join(c for c in p if c.isdigit() or c == '-')
                    if limpio:
                        try:
                            numeros_en_salida.append(int(limpio))
                        except ValueError:
                            pass
                
                # Si no encontramos 3 números en la salida, o no están ordenados exactamente
                if len(numeros_en_salida) < 3:
                    return False
                
                # Tomar los últimos 3 números o buscar coincidencia
                # e.g., si los números están exactamente en la lista_esperada consecutivamente
                for i in range(len(numeros_en_salida) - 2):
                    if numeros_en_salida[i:i+3] == lista_esperada:
                        return True
                return False

        except Exception:
            return False
            
        return True
