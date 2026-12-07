"""Temario del curso: índice por unidades, ruta de aprendizaje y lecciones nuevas (semanas 1 a 16)."""
from django.contrib import messages
from django.http import Http404
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from core.learning_state import unlock_unit, visited_slugs
from core.models import UserProgress
from nonlinear.throttle import throttle
from nonlinear.views import json_endpoint

from .catalog import LESSON_SLUGS, SEQUENCE, TOTAL_WEEKS, UNIT_BY_NUMBER, UNITS
from .lessons import LESSONS
from .navigation import assessment_for
from .route import completed_slugs, route_states, unit_assessment_state, unit_states
from .videos import VIDEOS

MODULE = 'temario'


def entry_url(entry):
    if entry['kind'] == 'lesson':
        return reverse('temario:lesson', args=[entry['slug']])
    return reverse(f"{entry['kind']}:page", args=[entry['slug']])


def units_context(request):
    """Unidades con sus semanas, enlaces, avance y estado en la ruta. Lo usan el índice, la portada y la barra lateral."""
    done, visited, states = completed_slugs(request), visited_slugs(request), route_states(request)
    units = []
    for unit in UNITS:
        state = states[unit['number']]
        weeks, total, finished = [], 0, 0
        for week in unit['weeks']:
            entries = [{**entry, 'url': entry_url(entry), 'completed': entry['slug'] in done,
                        'visited': entry['slug'] in visited} for entry in week['entries']]
            total += len(entries)
            finished += sum(entry['completed'] for entry in entries)
            weeks.append({**week, 'entries': entries, 'completed': all(entry['completed'] for entry in entries)})
        assessment = assessment_for(unit)
        if assessment:
            assessment = {**assessment, **unit_assessment_state(unit['number'], visited)}
        units.append({**unit, 'weeks': weeks, 'total': total, 'finished': finished, **{k: v for k, v in state.items() if k != 'number'},
                      'assessment': assessment, 'video': VIDEOS.get(unit['number']),
                      'unlock_url': reverse('temario:unlock', args=[unit['number']]),
                      'url': f"{reverse('home')}#unidad-{unit['number']}"})
    return units


def index(request):
    if request.path == reverse('temario:index'):
        return redirect('home')
    units = units_context(request)
    total = sum(unit['total'] for unit in units)
    finished = sum(unit['finished'] for unit in units)
    open_units = [unit for unit in units if not unit['locked']]
    next_entry = next((entry for unit in open_units for week in unit['weeks'] for entry in week['entries']
                       if not entry['completed']), None)
    current = next((unit for unit in units if unit['status'] == 'current'), None)
    return render(request, 'temario/index.html', {
        'units': units, 'total_weeks': TOTAL_WEEKS, 'total_items': total, 'finished_items': finished,
        'overall_percent': round(finished / total * 100) if total else 0,
        'next_entry': next_entry, 'current_unit': current,
        'done_units': sum(unit['status'] == 'done' for unit in units),
    })


def lesson(request, slug):
    content = LESSONS.get(slug)
    if not content:
        raise Http404()
    position = next(i for i, entry in enumerate(SEQUENCE) if entry['slug'] == slug)
    neighbours = {}
    for key, offset in (('previous', -1), ('next', 1)):
        if 0 <= position + offset < len(SEQUENCE):
            other = SEQUENCE[position + offset]
            neighbours[key] = {**other, 'url': entry_url(other), 'unit_title': UNIT_BY_NUMBER[other['unit']]['title']}
    unit = UNIT_BY_NUMBER[content['unit']]
    siblings = [{**entry, 'url': entry_url(entry)} for week in unit['weeks'] for entry in week['entries']]
    done = completed_slugs(request)
    for sibling in siblings:
        sibling['completed'] = sibling['slug'] in done
    return render(request, 'temario/lesson.html', {
        'lesson': content, 'unit': unit, 'topic': slug, 'siblings': siblings,
        'week_title': next(week['title'] for week in unit['weeks'] if week['week'] == content['week']),
        'completed': slug in done, **neighbours,
    })


def unit_quiz(request, number):
    """Autoevaluación de una unidad a partir de las preguntas de sus lecciones (unidades sin motor propio)."""
    unit = UNIT_BY_NUMBER.get(number)
    if not unit:
        raise Http404()
    assessment = assessment_for(unit)
    if not assessment or assessment['scope']:
        raise Http404()
    visited = visited_slugs(request)
    gate = unit_assessment_state(number, visited)
    questions = []
    for week in unit['weeks']:
        for entry in week['entries']:
            if entry['kind'] == 'lesson':
                for item in LESSONS[entry['slug']]['quiz']:
                    questions.append({**item, 'lesson': entry['title'], 'url': entry_url(entry)})
    return render(request, 'temario/unit_quiz.html', {
        'unit': unit, 'questions': questions, 'gate': gate, 'state': route_states(request)[number],
        'unit_url': f"{reverse('home')}#unidad-{number}",
    })


@require_POST
def unlock(request, number):
    """Desbloqueo manual de una unidad: el estudiante decide adelantarse y la ruta lo señala."""
    unit = UNIT_BY_NUMBER.get(number)
    if not unit:
        raise Http404()
    if route_states(request)[number]['locked']:
        unlock_unit(request, number)
        messages.success(request, f"Unidad {number} · {unit['title']} desbloqueada manualmente. Ya puedes abrir sus temas.")
    return redirect(f"{reverse('home')}#unidad-{number}")


@throttle('temario-progress')
@json_endpoint
def progress(request, data):
    """Marca o desmarca una lección como completada. Mismo almacenamiento que los módulos 1 y 2."""
    slug = str(data.get('topic', ''))
    if slug not in LESSON_SLUGS:
        raise Http404()
    completed = bool(data.get('completed', True))
    before = route_states(request)
    if request.user.is_authenticated:
        UserProgress.objects.update_or_create(
            user=request.user, module=MODULE, topic=slug,
            defaults={'progress_percentage': 100 if completed else 0, 'completed': completed})
    else:
        topics = set(request.session.get('completed_topics', []))
        topics = topics | {slug} if completed else topics - {slug}
        request.session['completed_topics'] = sorted(topics)
    after = route_states(request)
    unit = UNIT_BY_NUMBER[LESSONS[slug]['unit']]
    state = after[unit['number']]
    following = UNIT_BY_NUMBER.get(unit['number'] + 1)
    unlocked = (following if following and before[following['number']]['locked'] and not after[following['number']]['locked']
                else None)
    return {'success': True, 'completed': completed,
            'unit_finished': state['finished'], 'unit_total': state['total'], 'unit_complete': state['complete'],
            'unlocked_unit': {'number': unlocked['number'], 'title': unlocked['title'],
                              'url': f"{reverse('home')}#unidad-{unlocked['number']}"} if unlocked else None,
            'message': 'Tema completado. Tu avance quedó guardado.' if completed else 'Tema marcado como pendiente.'}


__all__ = ['entry_url', 'completed_slugs', 'units_context', 'index', 'lesson', 'unit_quiz', 'unlock', 'progress',
           'unit_states']
