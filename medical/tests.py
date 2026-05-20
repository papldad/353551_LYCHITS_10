from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from datetime import date, timedelta
from unittest.mock import patch
from .models import (
    Client as ClientModel, Doctor, Department, Service, Sale, 
    AppointmentSchedule, PlannedVisit, Diagnosis, ClientCard, 
    DoctorCategory, DoctorSpecialization, ClientDiagnosis
)
from .forms import ClientForm, DoctorForm
from .models import validate_phone, validate_age_18


# ================= ВАЛИДАТОРЫ =================
class ValidatorsTest(TestCase):
    def test_valid_phone(self):
        for num in ["+375(29)123-45-67", "+375(33)987-65-43"]:
            validate_phone(num)  

    def test_invalid_phone(self):
        with self.assertRaises(ValidationError):
            validate_phone("bad_format")

    def test_age_18_plus(self):
        validate_age_18(date.today() - timedelta(days=20*365))
        with self.assertRaises(ValidationError):
            validate_age_18(date.today() - timedelta(days=10*365))


# ================= МОДЕЛИ =================
class ModelsTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dept = Department.objects.create(name="Терапия")
        cls.client_obj = ClientModel.objects.create(
            first_name="Анна", last_name="Иванова", 
            birth_date=date(1990, 1, 1), phone="+375(29)111-22-33"
        )
        cls.service = Service.objects.create(name="Приём", price=50.0, department=cls.dept)

    def test_str_and_age(self):
        self.assertEqual(str(self.client_obj), "Иванова Анна")
        self.assertGreater(self.client_obj.age, 18)

    def test_relations(self):
        card = ClientCard.objects.create(
            client=self.client_obj, 
            card_number="C1", 
            discount_percent=5.0
        )
        self.assertEqual(self.client_obj.card, card)
        
        sale = Sale.objects.create(client=self.client_obj)
        sale.services.add(self.service)
        self.assertEqual(sale.total_price, 50.0)


# ================= ФОРМЫ =================
class FormsTest(TestCase):
    def setUp(self):
        self.dept = Department.objects.create(name="Хирургия")

    def test_valid_forms(self):
        # Даты передаём как строки 'YYYY-MM-DD'
        f1 = ClientForm({
            'first_name':'А', 'last_name':'Б', 
            'birth_date':'1990-01-01', 
            'phone':'+375(29)123-45-67'
        })
        self.assertTrue(f1.is_valid(), f"Errors: {f1.errors}")
        
        f2 = DoctorForm({
            'first_name':'Д', 'last_name':'Т', 
            'birth_date':'1980-01-01', 
            'phone':'+375(33)111-22-33', 
            'department': self.dept.pk
        })
        self.assertTrue(f2.is_valid(), f"Errors: {f2.errors}")

    def test_invalid_forms(self):
        # Невалидный телефон + возраст <18
        f1 = ClientForm({
            'first_name':'А', 'last_name':'Б', 
            'birth_date': date.today().isoformat(),  # Сегодня = <18 лет
            'phone':'bad_format'
        })
        self.assertFalse(f1.is_valid())
        has_phone_err = 'phone' in f1.errors
        has_age_err = '__all__' in f1.errors or any('18' in str(e) for e in f1.errors.values())
        self.assertTrue(has_phone_err or has_age_err)


# ================= VIEWS  =================
class ViewsCoverageTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'a@b.c', 'pass123')
        cls.user = User.objects.create_user('user', 'u@b.c', 'pass123')
        cls.dept = Department.objects.create(name="Тест")
        cls.cat = DoctorCategory.objects.create(name="Высшая")
        cls.doc = Doctor.objects.create(
            first_name="Иван", last_name="Врач",
            birth_date=date(1980,1,1), phone="+375(29)111-22-33",
            department=cls.dept, category=cls.cat
        )
        cls.client_m = ClientModel.objects.create(
            first_name="Тест", last_name="Клиент",
            birth_date=date(1990,1,1), phone="+375(29)123-45-67"
        )
        cls.service = Service.objects.create(name="Услуга", price=50.0, department=cls.dept)
        
        sale = Sale.objects.create(client=cls.client_m)
        sale.services.add(cls.service)
        PlannedVisit.objects.create(
            client=cls.client_m, doctor=cls.doc, service=cls.service,
            visit_date=date.today(), status='pending'
        )

    def setUp(self):
        self.c = Client()

    def test_public_views(self):
        self.assertEqual(self.c.get(reverse('home')).status_code, 200)
        self.assertEqual(self.c.get(reverse('services_list')).status_code, 200)
        self.assertEqual(self.c.get(reverse('services_list') + '?category=1&sort=price&search=У').status_code, 200)
        self.assertEqual(self.c.get(reverse('register')).status_code, 200)
        self.assertEqual(self.c.get(reverse('login')).status_code, 200)

    def test_auth_redirects(self):
        self.assertRedirects(self.c.get(reverse('dashboard')), f"{reverse('login')}?next=/dashboard/")
        self.assertRedirects(self.c.get(reverse('statistics')), f"{reverse('login')}?next=/statistics/")
        self.assertRedirects(self.c.get(reverse('client_list')), f"{reverse('login')}?next=/client_list/")

    def test_user_dashboard(self):
        self.c.login(username='user', password='pass123')
        self.assertEqual(self.c.get(reverse('dashboard')).status_code, 200)
        self.c.logout()

    def test_admin_views_and_crud(self):
        self.c.login(username='admin', password='pass123')
        
        self.assertEqual(self.c.get(reverse('dashboard')).status_code, 200)
        self.assertEqual(self.c.get(reverse('statistics')).status_code, 200)
        
        self.assertEqual(self.c.get(reverse('client_list')).status_code, 200)
        self.assertEqual(self.c.get(reverse('client_list') + '?search=Тест&sort=id').status_code, 200)
        self.assertEqual(self.c.get(reverse('doctor_list')).status_code, 200)
        
        self.assertEqual(self.c.get(reverse('client_create')).status_code, 200)
        resp = self.c.post(reverse('client_create'), {
            'first_name': 'New', 'last_name': 'Client', 
            'birth_date': '1990-01-01', 
            'phone': '+375(29)123-45-67'
        })
        self.assertEqual(resp.status_code, 302)
        new_client = ClientModel.objects.get(last_name='Client')

        self.assertEqual(self.c.get(reverse('client_update', args=[new_client.pk])).status_code, 200)
        resp = self.c.post(reverse('client_update', args=[new_client.pk]), {
            'first_name': 'Updated', 'last_name': 'Client', 
            'birth_date': '1990-01-01', 
            'phone': '+375(29)123-45-67'
        })
        self.assertEqual(resp.status_code, 302)

        self.assertEqual(self.c.get(reverse('client_delete', args=[new_client.pk])).status_code, 200)
        resp = self.c.post(reverse('client_delete', args=[new_client.pk]))
        self.assertEqual(resp.status_code, 302)

        self.assertEqual(self.c.get(reverse('doctor_create')).status_code, 200)
        resp = self.c.post(reverse('doctor_create'), {
            'first_name': 'Dr', 'last_name': 'Test', 
            'birth_date': '1980-01-01', 
            'phone': '+375(33)111-22-33', 
            'department': self.dept.pk
        })
        self.assertEqual(resp.status_code, 302)

    @patch('medical.views.requests.get')
    def test_api_error_handling(self, mock_get):
        mock_get.side_effect = Exception("Network error")
        self.c.login(username='admin', password='pass123')
        resp = self.c.get(reverse('external_api_data'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['exchange_rates'], [])
        self.assertEqual(resp.context['weather'], {})