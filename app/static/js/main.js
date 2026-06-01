/**
 * LogicWeb UTA - Client-Side Interactive Engine (EdTech Cozy Redesign)
 * Orchestrates AJAX submissions, handles paper stamp animations,
 * manages academic classroom tabs, and coordinates C++ annotator interaction.
 */

document.addEventListener("DOMContentLoaded", () => {
    // 0. Inicializar y Gestionar el Tema (Claro / Oscuro)
    const themeBtn = document.getElementById("theme-toggle-btn");
    const themeIcon = document.getElementById("theme-toggle-icon");
    
    const aplicarTema = (tema) => {
        if (tema === "light") {
            document.documentElement.setAttribute("data-theme", "light");
            if (themeIcon) {
                themeIcon.className = "bi bi-moon-fill text-accent";
            }
        } else {
            document.documentElement.removeAttribute("data-theme");
            if (themeIcon) {
                themeIcon.className = "bi bi-sun-fill text-warning";
            }
        }
    };

    // Inicialización al cargar la página
    const temaGuardado = localStorage.getItem("theme") || "dark";
    aplicarTema(temaGuardado);

    // Evento Click para alternar temas
    if (themeBtn) {
        themeBtn.addEventListener("click", () => {
            const temaActual = document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark";
            const nuevoTema = temaActual === "light" ? "dark" : "light";
            localStorage.setItem("theme", nuevoTema);
            aplicarTema(nuevoTema);
        });
    }

    // Evento click para restaurar código original
    const btnReset = document.getElementById("btn-reset-code");
    const editor = document.getElementById("editor-codigo");
    const btnConfirmarRestaurar = document.getElementById("btn-confirmar-restaurar-ok");
    if (btnReset && editor) {
        const modalEl = document.getElementById("modalConfirmarRestaurar");
        const modalInstance = new bootstrap.Modal(modalEl);
        
        btnReset.addEventListener("click", () => {
            modalInstance.show();
        });
        
        if (btnConfirmarRestaurar) {
            btnConfirmarRestaurar.addEventListener("click", () => {
                editor.value = editor.getAttribute("data-original");
                modalInstance.hide();
                if (typeof showToast === "function") {
                    showToast("Código original restaurado con éxito.", "success");
                }
            });
        }
    }


    // Autofocus automático al primer campo de entrada editable de cualquier formulario visible
    const primerInput = document.querySelector("form input:not([type='hidden']):not([readonly]):not([disabled]), form select:not([disabled]), form textarea:not([readonly])");
    if (primerInput) {
        setTimeout(() => {
            primerInput.focus();
        }, 100);
    }

    // 1. Inicializar el anotador táctil de C++
    const lineasCodigo = document.querySelectorAll(".code-line-commented");
    const panelExplicacion = document.getElementById("cpp-line-explanation");
    
    lineasCodigo.forEach(linea => {
        linea.addEventListener("click", () => {
            lineasCodigo.forEach(l => l.classList.remove("code-line-active"));
            linea.classList.add("code-line-active");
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
            const verdictPlaceholder = document.getElementById("verdict-placeholder-card");
            
            const formData = new FormData(formEjecutar);
            const data = {};
            formData.forEach((value, key) => data[key] = value);
            
            const editorEl = document.getElementById("editor-codigo");
            if (editorEl) {
                data["codigo"] = editorEl.value;
            }
            
            let hayErrores = false;
            formEjecutar.querySelectorAll("input").forEach(input => {
                if (input.value.trim() === "") {
                    input.classList.add("is-invalid");
                    hayErrores = true;
                } else {
                    input.classList.remove("is-invalid");
                }
            });
            
            if (hayErrores) return;

            // Mostrar cargando con desenfoque
            if (loadingOverlay) loadingOverlay.style.display = "flex";
            if (btnSubmit) {
                btnSubmit.disabled = true;
                btnSubmit.innerHTML = `<span class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>Compilando C++...`;
            }

            try {
                const respuesta = await fetch(`/interactive/${ejercicioId}/run`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(data)
                });
                
                const resultado = await respuesta.json();
                
                if (resultado.success) {
                    // Ocultar placeholder inicial
                    if (verdictPlaceholder) {
                        verdictPlaceholder.classList.add("d-none");
                        verdictPlaceholder.classList.remove("d-flex");
                    }
                    
                    // Renderizar veredicto interactivo (Sello del Docente + Pestañas)
                    actualizarVeredictoUI(resultado, verdictContainer, ejercicioId);
                    
                    // Sincronizar tabla de intentos sin recarga
                    agregarIntentoATabla(resultado, data);
                    
                    verdictContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                } else {
                    mostrarAlertaVisual(resultado.error || "Error en la compilación.");
                }
                
            } catch (error) {
                console.error("Fetch error:", error);
                mostrarAlertaVisual("Fallo de red al conectar con el servidor de evaluación.");
            } finally {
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
 * Renderiza el veredicto didáctico con el "Sello del Docente" y un sistema de pestañas de cuaderno de laboratorio
 */
function actualizarVeredictoUI(resultado, container, ejercicioId) {
    if (!container) return;
    
    const { estado_oj, salida, tiempo_ejecucion, feedback } = resultado;
    ejercicioId = parseInt(ejercicioId);
    
    // Determinar tokens del sello
    let claseCard = "verdict-ac";
    let textStamp = "ÉXITO";
    let classStamp = "stamp-mark-ac";
    
    if (estado_oj === "WA") {
        claseCard = "verdict-wa";
        textStamp = "FALLIDO";
        classStamp = "stamp-mark-wa";
    } else if (estado_oj === "RE") {
        claseCard = "verdict-re";
        textStamp = "ERROR RE";
        classStamp = "stamp-mark-re";
    } else if (estado_oj === "TLE") {
        claseCard = "verdict-tle";
        textStamp = "LÍMITE TLE";
        classStamp = "stamp-mark-tle";
    }
    
    // Generar recomendaciones
    const listaRecomendaciones = feedback.recomendaciones.map(rec => `
        <li class="mb-2 d-flex align-items-start">
            <i class="bi bi-arrow-right-short text-accent me-1 fs-5 mt-0.5"></i>
            <span>${rec}</span>
        </li>
    `).join("");

    // Generar botón de navegación del siguiente reto en caso de éxito
    let nextButtonHtml = "";
    if (estado_oj === "AC") {
        if (ejercicioId < 24) {
            nextButtonHtml = `
                <div class="mt-4 pt-3 border-top border-secondary border-opacity-15 text-center">
                    <a href="/interactive/${ejercicioId + 1}" class="btn btn-success rounded-pill px-4 py-2.5 w-100 fw-bold d-flex align-items-center justify-content-center hover-white">
                        <span>Ir al Siguiente Reto (Reto #${ejercicioId + 1})</span>
                        <i class="bi bi-arrow-right-circle-fill ms-2 fs-5"></i>
                    </a>
                </div>
            `;
        } else {
            nextButtonHtml = `
                <div class="mt-4 pt-3 border-top border-secondary border-opacity-15 text-center">
                    <a href="/theory/path" class="btn btn-warning rounded-pill px-4 py-2.5 w-100 fw-bold d-flex align-items-center justify-content-center">
                        <i class="bi bi-trophy-fill me-2 fs-5 text-dark"></i>
                        <span class="text-dark">¡Felicidades! Has completado todos los retos del mapa</span>
                    </a>
                </div>
            `;
        }
    }

    // Generar explicación del concepto clave por ejercicio
    let conceptoClave = "";
    if (ejercicioId === 1) {
        conceptoClave = `
            <p><strong>Límite de Tipo Físico en C++:</strong> En C++, un <code>int</code> tiene un límite firmado de 32 bits (2,147,483,647). Al calcular el factorial de 13, el número resultante supera esta capacidad física.</p>
            <p class="mb-0">El procesador de la máquina no detiene el programa, simplemente desborda el bit de signo, devolviendo un valor inválido (negativo). Para solucionar esto en programas reales, se debe validar preventivamente el número o emplear variables tipo <code>long long</code> de 64 bits.</p>
        `;
    } else if (ejercicioId === 2) {
        conceptoClave = `
            <p><strong>Condicionales Compuestos en C++:</strong> El orden de evaluación y la precedencia de operadores lógicos es vital. La expresión <code>(year % 4 == 0 && year % 100 != 0) || (year % 400 == 0)</code> evalúa primero los paréntesis.</p>
            <p class="mb-0">Si ingresaste <strong>0</strong>, el simulador del Juez C++ provocó una división por cero didáctica (Floating Point Exception) para demostrar que los valores atípicos colapsan ejecutables que no validan sus parámetros.</p>
        `;
    } else if (ejercicioId === 3) {
        conceptoClave = `
            <p><strong>Complejidad e Iteración Optimizada:</strong> En el bucle de validación de primos, la condición de parada <code>i * i <= n</code> es equivalente a evaluar hasta la raíz cuadrada de N (√N).</p>
            <p class="mb-0">Esto reduce el número de operaciones de millones de ciclos a solo unos pocos miles, garantizando que el programa nunca exceda el tiempo límite de ejecución (TLE) en el servidor y protegiendo tus bases de datos.</p>
        `;
    } else if (ejercicioId === 4) {
        conceptoClave = `
            <p><strong>Ordenación de Vectores:</strong> El uso de <code>std::sort</code> implementa el algoritmo <em>Introsort</em> (una mezcla híbrida de QuickSort, HeapSort e InsertionSort).</p>
            <p class="mb-0">Es una de las funciones más rápidas y seguras de C++ estándar, ideal para ordenar ráfagas de datos en pilotos automáticos e instrumentos de aviónica.</p>
        `;
    }

    container.innerHTML = `
        <div class="card card-glass border-0 verdict-card ${claseCard} mb-4 position-relative">
            <!-- Sello del Docente (Signature Watermark) -->
            <div class="stamp-mark ${classStamp}">
                ${textStamp}
            </div>

            <div class="card-body p-1">
                <h5 class="text-white fw-bold mb-1">${feedback.titulo}</h5>
                <p class="text-muted small mb-3"><i class="bi bi-cpu me-1"></i> Invocado con éxito en ${tiempo_ejecucion} ms</p>

                <!-- Pestañas del Cuaderno de Laboratorio -->
                <ul class="nav nav-tabs nav-tabs-classroom border-secondary border-opacity-25" id="classroomTabs" role="tablist">
                    <li class="nav-item" role="presentation">
                        <button class="nav-link active" id="analisis-tab" data-bs-toggle="tab" data-bs-target="#analisis-pane" type="button" role="tab" aria-controls="analisis-pane" aria-selected="true">
                            <i class="bi bi-journal-text me-1"></i> Análisis
                        </button>
                    </li>
                    <li class="nav-item" role="presentation">
                        <button class="nav-link" id="consola-tab" data-bs-toggle="tab" data-bs-target="#consola-pane" type="button" role="tab" aria-controls="consola-pane" aria-selected="false">
                            <i class="bi bi-terminal me-1"></i> Consola C++
                        </button>
                    </li>
                    <li class="nav-item" role="presentation">
                        <button class="nav-link" id="concepto-tab" data-bs-toggle="tab" data-bs-target="#concepto-pane" type="button" role="tab" aria-controls="concepto-pane" aria-selected="false">
                            <i class="bi bi-lightbulb me-1"></i> Concepto Clave
                        </button>
                    </li>
                </ul>

                <!-- Contenido de las Pestañas -->
                <div class="tab-content" id="classroomTabsContent">
                    <!-- Ficha 1: Análisis Didáctico -->
                    <div class="tab-pane fade show active" id="analisis-pane" role="tabpanel" aria-labelledby="analisis-tab" tabindex="0">
                        <div class="bg-dark bg-opacity-20 p-3 rounded border border-light border-opacity-5">
                            <h6 class="text-white mb-2 small fw-bold">
                                <i class="bi bi-journal-bookmark-fill text-warning me-1"></i> Notas del Profesor:
                            </h6>
                            <ul class="list-unstyled mb-0 text-secondary small">
                                ${listaRecomendaciones}
                            </ul>
                        </div>
                    </div>

                    <!-- Ficha 2: Consola stdout C++ -->
                    <div class="tab-pane fade" id="consola-pane" role="tabpanel" aria-labelledby="consola-tab" tabindex="0">
                        <p class="text-muted small mb-2">Flujo de salida estándar (std::cout) capturado:</p>
                        <pre class="bg-black text-light p-3 rounded font-monospace small border border-secondary border-opacity-20 mb-0" style="max-height: 160px; overflow-y: auto;"><code>${salida || '(Sin salida)'}</code></pre>
                    </div>

                    <!-- Ficha 3: Concepto Clave C++ -->
                    <div class="tab-pane fade" id="concepto-pane" role="tabpanel" aria-labelledby="concepto-tab" tabindex="0">
                        <div class="bg-dark bg-opacity-35 p-3 rounded border border-secondary border-opacity-20 small text-secondary">
                            ${conceptoClave}
                        </div>
                    </div>
                </div>
                ${nextButtonHtml}
            </div>
        </div>
    `;
    container.style.display = "block";
    
    // Inicializar el sistema de pestañas de Bootstrap en el contenedor inyectado
    const triggerTabList = [].slice.call(container.querySelectorAll('#classroomTabs button'));
    triggerTabList.forEach(triggerEl => {
        const tabTrigger = new bootstrap.Tab(triggerEl);
        triggerEl.addEventListener('click', event => {
            event.preventDefault();
            tabTrigger.show();
        });
    });
}

/**
 * Inserta de manera asíncrona el nuevo intento al inicio de la tabla en el DOM
 */
function agregarIntentoATabla(resultado, inputs) {
    const tablaCuerpo = document.getElementById("attempts-table-body");
    const vacioAlerta = document.getElementById("no-attempts-alert");
    
    if (!tablaCuerpo) return;
    if (vacioAlerta) vacioAlerta.style.display = "none";
    
    const { intento_id, estado_oj, salida, feedback } = resultado;
    const inputsStr = Object.entries(inputs).map(([k, v]) => `<strong>${k}:</strong> ${v}`).join(", ");
    
    let badgeClass = "badge-oj-ac";
    let badgeText = "Éxito";
    if (estado_oj === "WA") {
        badgeClass = "badge-oj-wa";
        badgeText = "Fallecido";
    } else if (estado_oj === "RE" || estado_oj === "TLE") {
        badgeClass = "badge-oj-re";
        badgeText = `Fallecido (${estado_oj})`;
    } else if (estado_oj !== "AC") {
        badgeClass = "badge-oj-re";
        badgeText = estado_oj;
    }
    
    const fecha = new Date().toLocaleString('es-ES', { hour12: false });
    
    // Fila principal clicable
    const nuevaFila = document.createElement("tr");
    nuevaFila.className = "animate-fade-in accordion-toggle cursor-pointer bg-transparent border-bottom border-secondary border-opacity-20 text-light-emphasis small";
    nuevaFila.setAttribute("data-bs-toggle", "collapse");
    nuevaFila.setAttribute("data-bs-target", `#collapse-attempt-${intento_id}`);
    nuevaFila.setAttribute("aria-expanded", "false");
    
    nuevaFila.innerHTML = `
        <td>
            <div class="d-flex align-items-center">
                <i class="bi bi-chevron-down text-muted me-2 collapse-chevron"></i>
                <span class="text-muted small">#${intento_id}</span>
            </div>
        </td>
        <td><code class="text-light-accent">${inputsStr}</code></td>
        <td><pre class="bg-dark text-light p-1 rounded font-monospace small mb-0 d-inline-block px-2" style="max-width: 250px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;"><code>${salida.split('\n')[0] || ''}</code></pre></td>
        <td><span class="badge badge-oj ${badgeClass}">${badgeText}</span></td>
        <td><span class="text-muted small">${fecha}</span></td>
    `;
    
    // Fila colapsable de detalle
    const nuevaFilaDetalle = document.createElement("tr");
    nuevaFilaDetalle.className = "border-0";
    
    const recomendaciones = (feedback && feedback.recomendaciones && feedback.recomendaciones.length > 0)
        ? feedback.recomendaciones.map(rec => `
            <li class="mb-1.5 d-flex align-items-start">
                <i class="bi bi-arrow-right-short text-accent me-1 fs-6 mt-0.5"></i>
                <span>${rec}</span>
            </li>
        `).join("")
        : `<li class="text-muted small">No hay recomendaciones adicionales para este intento.</li>`;
        
    nuevaFilaDetalle.innerHTML = `
        <td colspan="5" class="p-0 border-0">
            <div class="collapse" id="collapse-attempt-${intento_id}">
                <div class="p-3 my-2 rounded border border-secondary border-opacity-15 bg-black bg-opacity-35 mx-3 text-start">
                    <div class="row">
                        <div class="col-md-6 mb-3 mb-md-0">
                            <h6 class="text-white fw-bold mb-2 small">
                                <i class="bi bi-chat-left-text-fill text-accent me-1"></i> Retroalimentación Académica:
                            </h6>
                            <ul class="list-unstyled mb-0 text-secondary small">
                                ${recomendaciones}
                            </ul>
                        </div>
                        <div class="col-md-6">
                            <h6 class="text-white fw-bold mb-2 small">
                                <i class="bi bi-terminal-fill text-accent me-1"></i> Salida stdout Completa:
                            </h6>
                            <pre class="attempt-details-pre text-light p-2.5 rounded font-monospace small mb-0" style="max-height: 150px; overflow-y: auto; font-size: 0.85rem;"><code>${salida}</code></pre>
                        </div>
                    </div>
                </div>
            </div>
        </td>
    `;
    
    // Insertamos ambas filas consecutivamente al inicio
    tablaCuerpo.insertBefore(nuevaFila, tablaCuerpo.firstChild);
    tablaCuerpo.insertBefore(nuevaFilaDetalle, nuevaFila.nextSibling);
}

/**
 * Muestra alertas de red amigables
 */
function mostrarAlertaVisual(mensaje) {
    if (typeof showToast === "function") {
        showToast(mensaje, "danger");
    } else {
        alert(mensaje);
    }
}
