"""Registra visitas a temas sin imponer un orden obligatorio de navegación."""
from temario.catalog import ALL_SLUGS
ENTRY_VIEWS = {'temario': 'lesson', 'nonlinear': 'page', 'linear': 'page'}
class CourseRouteMiddleware:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request): return self.get_response(request)
    def process_view(self, request, view, args, kwargs):
        match, slug = request.resolver_match, kwargs.get('slug')
        if match and ENTRY_VIEWS.get(match.namespace) == match.url_name and slug in ALL_SLUGS:
            from .learning_state import record_visit
            record_visit(request, slug)
        return None
