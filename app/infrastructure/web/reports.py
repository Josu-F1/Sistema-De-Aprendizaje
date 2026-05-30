"""
Blueprint de Reportes y Estadísticas - LogicWeb UTA
Controlador Flask para mostrar el cuadro de mando (Dashboard) del estudiante, insignias ganadas y el historial general de envíos.
"""

from flask import Blueprint, render_template, g
from app.infrastructure.web.auth import login_required
from app.infrastructure.database.repositories import SqliteEjercicioRepository, SqliteIntentoRepository
from app.application.use_cases.report_use_cases import ObtenerHistorialUsuarioUseCase, ObtenerEstadisticasUsuarioUseCase

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')

@reports_bp.route('/dashboard')
@login_required
def dashboard():
    """
    Recupera y compila todas las estadísticas e historial de intentos
    para renderizar un Dashboard interactivo y visualmente rico para el estudiante.
    """
    ejercicio_repo = SqliteEjercicioRepository()
    intento_repo = SqliteIntentoRepository()
    
    # 1. Recuperar el historial completo de intentos del estudiante
    historial_use_case = ObtenerHistorialUsuarioUseCase(intento_repo)
    intentos = historial_use_case.ejecutar(g.usuario.id)
    
    # 2. Compilar métricas e insignias gamificadas
    stats_use_case = ObtenerEstadisticasUsuarioUseCase(intento_repo, ejercicio_repo)
    stats = stats_use_case.ejecutar(g.usuario.id)
    
    # Mapear los ejercicios para asociar títulos en la tabla del historial
    ejercicios = {e.id: e for e in ejercicio_repo.obtener_todos()}

    return render_template(
        'reports/dashboard.html',
        intentos=intentos,
        stats=stats,
        ejercicios=ejercicios
    )
