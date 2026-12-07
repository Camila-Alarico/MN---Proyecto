"""Estado de la ruta de aprendizaje: temas abiertos y unidades desbloqueadas a mano.

Usa el mismo almacenamiento que los temas completados: la sesión para invitados y
`UserProgress` para cuentas, sin tablas nuevas.

* Tema abierto: fila `UserProgress` (con cualquier porcentaje) o lista de sesión `visited_topics`.
* Desbloqueo manual: fila `UserProgress` con module='ruta' y topic='unidad-N', o lista `unlocked_units`.
"""
from linear.catalog import TOPIC_SLUGS as LINEAR_SLUGS
from temario.catalog import ALL_SLUGS, LESSON_SLUGS, UNIT_BY_NUMBER

from .models import UserProgress

VISITED_KEY = 'visited_topics'
UNLOCKED_KEY = 'unlocked_units'
ROUTE_MODULE = 'ruta'
VISITED_PERCENT = 10


def module_for(slug):
    return 'temario' if slug in LESSON_SLUGS else 'linear' if slug in LINEAR_SLUGS else 'nonlinear'


def visited_slugs(request):
    """Temas que el estudiante abrió al menos una vez (los completados cuentan como abiertos)."""
    rows = request.session.get(VISITED_KEY, []) + request.session.get('completed_topics', [])
    if request.user.is_authenticated:
        rows += UserProgress.objects.filter(user=request.user).exclude(module=ROUTE_MODULE).values_list('topic', flat=True)
    return set(rows) & ALL_SLUGS


def record_visit(request, slug):
    if slug not in ALL_SLUGS:
        return
    if request.user.is_authenticated:
        UserProgress.objects.get_or_create(user=request.user, module=module_for(slug), topic=slug,
                                           defaults={'progress_percentage': VISITED_PERCENT})
        return
    visited = request.session.get(VISITED_KEY, [])
    if slug not in visited:
        request.session[VISITED_KEY] = sorted({*visited, slug})


def manual_unlocks(request):
    if request.user.is_authenticated:
        topics = UserProgress.objects.filter(user=request.user, module=ROUTE_MODULE, completed=True).values_list('topic', flat=True)
        numbers = (int(topic.rsplit('-', 1)[-1]) for topic in topics if topic.startswith('unidad-'))
    else:
        numbers = (int(number) for number in request.session.get(UNLOCKED_KEY, []))
    return {number for number in numbers if number in UNIT_BY_NUMBER}


def unlock_unit(request, number):
    if request.user.is_authenticated:
        UserProgress.objects.update_or_create(user=request.user, module=ROUTE_MODULE, topic=f'unidad-{number}',
                                              defaults={'progress_percentage': 100, 'completed': True})
        return
    request.session[UNLOCKED_KEY] = sorted({*request.session.get(UNLOCKED_KEY, []), number})
