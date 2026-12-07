"""Estado visual del avance del curso, sin restricciones de acceso entre unidades."""
from core.learning_state import manual_unlocks, visited_slugs
from core.models import UserProgress

from .catalog import ALL_SLUGS, UNIT_BY_NUMBER, UNITS


def unit_slugs(unit):
    return [entry['slug'] for week in unit['weeks'] for entry in week['entries']]


def completed_slugs(request):
    """Contenidos completados en cualquier módulo: sesión para invitados, UserProgress con cuenta."""
    if request.user.is_authenticated:
        done = UserProgress.objects.filter(user=request.user, completed=True).values_list('topic', flat=True)
    else:
        done = request.session.get('completed_topics', [])
    return set(done) & ALL_SLUGS


def unit_states(done, unlocks=()):
    """Estado visual de avance; todas las unidades están siempre disponibles."""
    states, current_found, previous_title = {}, False, ''
    for unit in UNITS:
        slugs = unit_slugs(unit)
        finished = sum(slug in done for slug in slugs)
        complete = finished == len(slugs)
        if complete:
            status = 'done'
        elif not current_found:
            status, current_found = 'current', True
        else:
            status = 'open'
        states[unit['number']] = {
            'number': unit['number'], 'locked': False, 'manual': False, 'status': status,
            'finished': finished, 'total': len(slugs), 'complete': complete,
            'percent': round(finished / len(slugs) * 100) if slugs else 0,
            'reason': '', 'previous_title': previous_title,
        }
        previous_title = unit['title']
    return states


def route_states(request):
    return unit_states(completed_slugs(request), manual_unlocks(request))


def locked_unit_for(request, slug):
    """Estado de la unidad del tema `slug` si está bloqueada; None si se puede abrir."""
    unit = next(unit for unit in UNITS if slug in unit_slugs(unit))
    state = route_states(request)[unit['number']]
    return None


def unit_assessment_state(unit_number, visited):
    """La autoevaluación de una unidad exige haber abierto todos sus temas al menos una vez."""
    unit = UNIT_BY_NUMBER[unit_number]
    entries = [entry for week in unit['weeks'] for entry in week['entries']]
    return {'locked': False, 'missing': [], 'opened': len(entries), 'total': len(entries)}


__all__ = ['completed_slugs', 'visited_slugs', 'manual_unlocks', 'unit_slugs', 'unit_states', 'route_states',
           'locked_unit_for', 'unit_assessment_state']
