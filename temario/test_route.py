"""Navegación libre entre unidades, registro de visitas y acceso a autoevaluaciones."""
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from core.models import UserProgress

from .catalog import UNIT_BY_NUMBER
from .route import unit_slugs, unit_states


def _complete(client, slugs):
    session = client.session
    session['completed_topics'] = sorted(set(session.get('completed_topics', [])) | set(slugs))
    session.save()


@override_settings(COURSE_ROUTE_LOCK=True)
class RouteLockTests(TestCase):
    def test_all_units_are_open_at_start(self):
        states = unit_states(set(), set())
        self.assertEqual(states[1]['status'], 'current')
        self.assertFalse(states[1]['locked'])
        self.assertTrue(all(not states[n]['locked'] for n in range(1, 8)))

    def test_completing_a_unit_unlocks_the_next(self):
        states = unit_states(set(unit_slugs(UNIT_BY_NUMBER[1])), set())
        self.assertEqual(states[1]['status'], 'done')
        self.assertEqual(states[2]['status'], 'current')
        self.assertFalse(states[3]['locked'])

    def test_manual_unlock_does_not_change_access(self):
        states = unit_states(set(), {3})
        self.assertFalse(states[3]['locked'])
        self.assertFalse(states[3]['manual'])
        self.assertFalse(states[4]['locked'])

    def test_lesson_is_accessible_without_completing_previous_units(self):
        response = self.client.get('/temario/exactitud-precision/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('exactitud-precision', self.client.session.get('visited_topics', []))

    def test_open_topic_is_recorded_as_visited(self):
        response = self.client.get('/ecuaciones-no-lineales/errores/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('errores', self.client.session['visited_topics'])

    def test_unlock_endpoint_opens_unit(self):
        response = self.client.post('/temario/unidad/3/desbloquear/')
        self.assertRedirects(response, '/#unidad-3', fetch_redirect_response=False)
        self.assertEqual(self.client.get('/ecuaciones-no-lineales/biseccion/').status_code, 200)
        home = self.client.get('/')
        self.assertContains(home, 'Disponible')

    def test_home_shows_all_units_and_youtube_video(self):
        response = self.client.get('/')
        self.assertContains(response, 'data-testid="unit-2"')
        self.assertNotContains(response, 'data-testid="unit-2-locked"')
        self.assertContains(response, 'Empezar el curso')
        self.assertContains(response, 'https://www.youtube.com/embed/Qf77s-X3rog')

    def test_progress_endpoint_reports_unlocked_unit(self):
        _complete(self.client, unit_slugs(UNIT_BY_NUMBER[1]))
        self.client.post('/temario/unidad/2/desbloquear/')
        self.client.get('/temario/exactitud-precision/')
        self.client.get('/temario/serie-taylor/')
        self.client.post('/temario/progreso/', {'topic': 'exactitud-precision'}, content_type='application/json')
        response = self.client.post('/temario/progreso/', {'topic': 'serie-taylor'}, content_type='application/json')
        payload = response.json()
        self.assertTrue(payload['unit_complete'])
        self.assertIsNone(payload['unlocked_unit'])


@override_settings(COURSE_ROUTE_LOCK=True)
class AssessmentGateTests(TestCase):
    def test_assessment_is_available_without_opening_topics(self):
        response = self.client.get('/')
        self.assertContains(response, 'data-testid="unit-1-assessment-link"')
        page = self.client.get('/evaluacion/?alcance=errores')
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'id="start-assessment" class="btn btn-primary" type="button">')
        start = self.client.post('/evaluacion/api/', {'action': 'start', 'scope': 'errores'}, content_type='application/json')
        self.assertEqual(start.status_code, 200)

    def test_unit_two_uses_its_assessment_scope(self):
        home = self.client.get('/')
        self.assertContains(home, 'data-testid="unit-2-assessment-link"')
        response = self.client.get('/evaluacion/?alcance=aproximacion')
        self.assertEqual(response.status_code, 200)
        start = self.client.post('/evaluacion/api/', {'action': 'start', 'scope': 'aproximacion'}, content_type='application/json')
        self.assertEqual(start.status_code, 200)

    def test_unit_quiz_is_not_used_for_engine_units(self):
        for number in range(1, 8):
            self.assertEqual(self.client.get(f'/temario/unidad/{number}/evaluacion/').status_code, 404)


class AccountAdoptionTests(TestCase):
    def test_visits_and_unlocks_move_to_account_on_login(self):
        user = get_user_model().objects.create_user('ana', password='clave-segura-123')
        self.client.get('/ecuaciones-no-lineales/errores/')
        self.client.post('/temario/unidad/3/desbloquear/')
        self.client.login(username='ana', password='clave-segura-123')
        self.assertTrue(UserProgress.objects.filter(user=user, topic='errores', completed=False).exists())
        home = self.client.get('/')
        self.assertContains(home, 'data-testid="unit-3-assessment-link"')
