"""Destinos de autoevaluación para las siete unidades del curso."""
from django.urls import reverse

ASSESSMENTS = {
    1: ('errores', 'Evaluar errores numéricos', 'Evalúa medidas de error, origen y tolerancia.'),
    3: ('unidad-2', 'Evaluar raíces de ecuaciones', 'Bisección, regla falsa, punto fijo, Newton, secante y raíces múltiples.'),
    4: ('modulo-2', 'Evaluar sistemas lineales', 'Formulación, Gauss, Gauss-Seidel y comparación.'),
    2: ('aproximacion', 'Evaluar aproximación', 'Taylor, redondeo y exactitud.'),
    5: ('ajuste-curvas', 'Evaluar ajuste de curvas', 'Mínimos cuadrados e interpolación.'),
    6: ('integracion', 'Evaluar integración y derivación', 'Reglas de integración y derivación numérica.'),
    7: ('edo', 'Evaluar ecuaciones diferenciales', 'Métodos de Euler y Euler modificado.'),
}


def assessment_for(unit):
    """`unit` es la entrada de `temario.catalog.UNITS`."""
    item = ASSESSMENTS.get(unit['number'])
    if item:
        scope, title, coverage = item
        return {'url': f"{reverse('assessment:page')}?alcance={scope}", 'title': title, 'coverage': coverage,
                'scope': scope}
    lessons = [entry['title'] for week in unit['weeks'] for entry in week['entries'] if entry['kind'] == 'lesson']
    if not lessons:
        return None
    return {'url': reverse('temario:unit-quiz', args=[unit['number']]), 'title': f"Evaluar {unit['title'].lower()}",
            'coverage': ', '.join(lessons) + '.', 'scope': None}
