/**
 * LogicWeb UTA - Client-Side Interactive Engine
 * Orchestrates AJAX submissions to the C++ judge, handles dynamic DOM updates,
 * manages loading states, and processes code visualization interactions.
 */

document.addEventListener("DOMContentLoaded", () => {
    // 1. Inicializar el visualizador interactivo de líneas de código C++
    const lineasCodigo = document.querySelectorAll(".code-line-commented");
    const panelExplicacion = document.getElementById("cpp-line-explanation");
    
    lineasCodigo.forEach(linea => {
        linea.addEventListener("click", () => {
            // Quitar clase activa de todas las líneas
            lineasCodigo.forEach(l => l.classList.remove("bg-primary-subtle", "border-start", "border-primary", "border-3"));
            
            // Activar la línea cliqueada
            linea.classList.add("bg-primary-subtle", "border-start", "border-primary", "border-3");
            
            // Obtener explicación desde el atributo de datos
            const explicacion = linea.getAttribute("data-explanation");
            if (panelExplicacion && explicacion) {
                panelExplicacion.innerHTML = `
                    <div class="d-flex align-items-start animate-fade-in">
                        <i class="bi bi-info-circle-fill text-accent fs-4 me-2 mt-1"></i>
                        <div>
                            <h6 class="text-white mb-1">Línea: <code>${linea.querySelector('code').innerText}</code></h6>
                            <p class="mb-0 text-muted small">${explicacion}</p>
                        </div>
                    </div>
                `;
            }
        });
    });

    // 2. Manejo interactivo del Formulario de Ejecución C++ (Juez Online)
    const formEjecutar = document.getElementById("form-ejecutar-ejercicio");
    if (formEjecutar) {
        formEjecutar.addEventListener("submit", async (e) => {
            e.preventDefault();
            
            const ejercicioId = formEjecutar.getAttribute("data-ejercicio-id");
            const loadingOverlay = document.getElementById("loading-overlay");
            const btnSubmit = formEjecutar.querySelector("button[type='submit']");
            const verdictContainer = document.getElementById("verdict-result-container");
            
            // Recoger datos del formulario
            const formData = new FormData(formEjecutar);
            const data = {};
            formData.forEach((value, key) => {
                data[key] = value;
            });
            
            // Validaciones preventivas en el cliente
            let hayErrores = false;
            formEjecutar.querySelectorAll("input").forEach(input => {
                if (input.value.trim() === "") {
                    input.classList.add("is-invalid");
                    hayErrores = true;
                } else {
                    input.classList.remove("is-invalid");
                }
            });
            
            if (hayErrores) {
                return;
            }

            // Mostrar estado de carga (Bootstrap spinners y overlay)
            if (loadingOverlay) loadingOverlay.style.display = "flex";
            if (btnSubmit) {
                btnSubmit.disabled = true;
                btnSubmit.innerHTML = `<span class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>Evaluando en Juez C++...`;
            }

            try {
                // Petición Fetch API asíncrona (JSON)
                const respuesta = await fetch(`/interactive/${ejercicioId}/run`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(data)
                });
                
                const resultado = await respuesta.json();
                
                if (resultado.success) {
                    // Actualizar el DOM con el veredicto del Juez C++
                    actualizarVeredictoUI(resultado, verdictContainer);
                    
                    // Sincronizar dinámicamente la tabla de intentos sin recargar
                    agregarIntentoATabla(resultado, data);
                    
                    // Desplazarse de forma fluida hacia el veredicto
                    verdictContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                } else {
                    mostrarAlertaVisual(resultado.error || "Ocurrió un error en la evaluación.");
                }
                
            } catch (error) {
                console.error("Error al enviar la petición:", error);
                mostrarAlertaVisual("Fallo de red o error interno en el servidor de compilación.");
            } finally {
                // Quitar estado de carga
                if (loadingOverlay) loadingOverlay.style.display = "none";
                if (btnSubmit) {
                    btnSubmit.disabled = false;
                    btnSubmit.innerHTML = `<i class="bi bi-play-circle-fill me-1"></i> Ejecutar e Invocar C++`;
                }
            }
        });
    }
});

/**
 * Renderiza dinámicamente las tarjetas de veredicto según el estado devuelto (AC, WA, RE, TLE)
 */
function actualizarVeredictoUI(resultado, container) {
    if (!container) return;
    
    const { estado_oj, salida, tiempo_ejecucion, feedback } = resultado;
    
    // Asignar icono y clase de color según el Online Judge
    let claseCard = "verdict-ac";
    let iconClass = "bi-check-circle-fill text-success";
    let badgeClass = "badge-oj-ac";
    
    if (estado_oj === "WA") {
        claseCard = "verdict-wa";
        iconClass = "bi-exclamation-triangle-fill text-warning";
        badgeClass = "badge-oj-wa";
    } else if (estado_oj === "RE" || estado_oj === "TLE") {
        claseCard = `verdict-${estado_oj.toLowerCase()}`;
        iconClass = "bi-exclamation-octagon-fill text-danger";
        badgeClass = "badge-oj-re";
    }
    
    // Construir la lista de recomendaciones
    const listaRecomendaciones = feedback.recomendaciones.map(rec => `
        <li class="mb-2 d-flex align-items-start">
            <i class="bi bi-arrow-right-short text-accent me-1 fs-5 mt-0.5"></i>
            <span>${rec}</span>
        </li>
    `).join("");

    container.innerHTML = `
        <div class="card card-glass border-0 verdict-card ${claseCard} animate-fade-in mb-4">
            <div class="card-body">
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h5 class="card-title m-0 d-flex align-items-center">
                        <i class="bi ${iconClass} fs-3 me-2"></i>
                        <span class="verdict-title fw-bold">${feedback.titulo}</span>
                    </h5>
                    <span class="badge badge-oj ${badgeClass}">${estado_oj}</span>
                </div>
                
                <div class="mb-3">
                    <p class="text-muted small mb-1">Métricas de Ejecución:</p>
                    <span class="badge bg-dark border border-secondary text-secondary py-1.5 px-3">
                        <i class="bi bi-clock me-1"></i> Tiempo: ${tiempo_ejecucion} ms
                    </span>
                </div>
                
                <div class="mb-3">
                    <p class="text-muted small mb-1">Salida Estándar (stdout C++):</p>
                    <pre class="bg-black text-light p-3 rounded font-monospace small border border-secondary mb-0" style="max-height: 200px; overflow-y: auto;"><code>${salida || '(Sin salida)'}</code></pre>
                </div>
                
                <div class="mt-3 bg-dark bg-opacity-25 p-3 rounded border border-light border-opacity-10">
                    <h6 class="text-white mb-2 fw-semibold">
                        <i class="bi bi-lightbulb-fill text-warning me-1"></i> Retroalimentación y Análisis de Lógica:
                    </h6>
                    <ul class="list-unstyled mb-0 text-secondary small">
                        ${listaRecomendaciones}
                    </ul>
                </div>
            </div>
        </div>
    `;
    container.style.display = "block";
}

/**
 * Inserta de manera asíncrona el nuevo intento al inicio de la tabla en el DOM
 */
function agregarIntentoATabla(resultado, inputs) {
    const tablaCuerpo = document.getElementById("attempts-table-body");
    const vacioAlerta = document.getElementById("no-attempts-alert");
    
    if (!tablaCuerpo) return;
    if (vacioAlerta) vacioAlerta.style.display = "none";
    
    const { intento_id, estado_oj, salida } = resultado;
    
    // Crear inputs de forma legible
    const inputsStr = Object.entries(inputs).map(([k, v]) => `<strong>${k}:</strong> ${v}`).join(", ");
    
    // Obtener badge class
    let badgeClass = "badge-oj-ac";
    if (estado_oj === "WA") badgeClass = "badge-oj-wa";
    if (estado_oj === "RE" || estado_oj === "TLE") badgeClass = "badge-oj-re";
    
    // Formatear fecha
    const fecha = new Date().toLocaleString('es-ES', { hour12: false });
    
    const nuevaFila = document.createElement("tr");
    nuevaFila.className = "animate-fade-in bg-transparent border-bottom border-secondary border-opacity-20";
    nuevaFila.innerHTML = `
        <td><span class="text-muted small">#${intento_id}</span></td>
        <td><code class="text-light-accent">${inputsStr}</code></td>
        <td><pre class="bg-dark text-light p-1 rounded font-monospace small mb-0 d-inline-block px-2" style="max-width: 250px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;"><code>${salida.split('\n')[0] || ''}</code></pre></td>
        <td><span class="badge badge-oj ${badgeClass}">${estado_oj}</span></td>
        <td><span class="text-muted small">${fecha}</span></td>
    `;
    
    // Insertar al principio de la tabla
    tablaCuerpo.insertBefore(nuevaFila, tablaCuerpo.firstChild);
}

/**
 * Muestra alertas emergentes ante errores de red o excepciones controladas
 */
function mostrarAlertaVisual(mensaje) {
    const mainContent = document.getElementById("main-content-area");
    if (!mainContent) return;
    
    const divAlerta = document.createElement("div");
    divAlerta.className = "alert alert-danger alert-dismissible fade show border-0 shadow-sm glass-alert container my-2";
    divAlerta.role = "alert";
    divAlerta.innerHTML = `
        <div class="d-flex align-items-center">
            <i class="bi bi-exclamation-octagon-fill fs-4 me-2"></i>
            <div>${mensaje}</div>
        </div>
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    mainContent.insertBefore(divAlerta, mainContent.firstChild);
}
