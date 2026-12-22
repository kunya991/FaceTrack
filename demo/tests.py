from django.test import SimpleTestCase, Client, override_settings
from demo.settings import TEMPLATES


@override_settings(ROOT_URLCONF="demo.urls", TEMPLATES=TEMPLATES)
class DemoTests(SimpleTestCase):
    def test_cases(self):
        for key, expected in [('night','8 ч 00 мин'), ('day','8 ч 30 мин'),
                              ('open','Смена открыта'), ('unknown','Вход отклонён')]:
            with self.subTest(key=key):
                response = self.client.post('/', {'case': key})
                self.assertContains(response, expected)
                self.assertNotContains(response, '<video')
                self.assertNotContains(response, '<script')
                if key == 'unknown':
                    self.assertNotContains(response, '<dl>')

    def test_private_routes_unavailable(self):
        for path in ['/admin/', '/media/test.jpg', '/login/face-auth/', '/dashboard/', '/sign-up/']:
            self.assertEqual(self.client.get(path).status_code, 404)

    def test_invalid(self):
        self.assertEqual(self.client.post('/', {'case':'bad'}).status_code, 400)
        self.assertEqual(Client(enforce_csrf_checks=True).post('/', {'case':'day'}).status_code, 403)

    def test_walkthrough(self):
        import re
        page = self.client.get('/story/')
        for title in ('Вход разрешён','Смена началась','Смена продолжается','Смена завершена',
                      'Отчёт по сменам','Итоги за 12–13 апреля','Вход сотрудника'):
            token = re.search('name="stage" value="([^"]+)"', page.content.decode())[1]
            page = self.client.post('/story/', {'stage':token})
            self.assertContains(page, title)
            if title == 'Отчёт по сменам':
                self.assertContains(page, '8 ч 00 мин')
                self.assertContains(page, 'Открыта')
            if title.startswith('Итоги'):
                self.assertContains(page, '16 ч 30 мин')
        self.assertEqual(self.client.post('/story/', {'stage':'bad'}).status_code,400)
