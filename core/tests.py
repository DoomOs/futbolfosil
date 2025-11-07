from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User


class CoreViewsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
    
    def test_landing_page_loads(self):
        """Verifica que la landing page carga correctamente"""
        response = self.client.get(reverse('core:landing'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Futbol Fosil')
    
    def test_login_page_loads(self):
        """Verifica que la página de login carga"""
        response = self.client.get(reverse('core:login'))
        self.assertEqual(response.status_code, 200)
    
    def test_panel_requires_authentication(self):
        """Verifica que el panel requiere autenticación"""
        response = self.client.get(reverse('core:panel'))
        self.assertEqual(response.status_code, 302)  # Redirect a login
    
    def test_panel_accessible_when_logged_in(self):
        """Verifica que el panel es accesible tras login"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('core:panel'))
        self.assertEqual(response.status_code, 200)
