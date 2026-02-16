from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()

class AuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user_data = {
            'nic': '987654321V',
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'password123',
            'password2': 'password123'
        }
        self.user = User.objects.create_user(
            nic='existinguser123',
            username='existinguser',
            email='existing@example.com',
            password='password123'
        )

    def test_registration(self):
        url = reverse('register')
        response = self.client.post(url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login(self):
        url = reverse('token_obtain_pair')
        data = {
            'nic': 'existinguser123',
            'password': 'password123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_refresh_token(self):
        # 1. Login to get refresh token
        login_url = reverse('token_obtain_pair')
        login_data = {'nic': 'existinguser123', 'password': 'password123'}
        login_response = self.client.post(login_url, login_data, format='json')
        refresh_token = login_response.data['refresh']

        # 2. Refresh
        refresh_url = reverse('token_refresh')
        data = {'refresh': refresh_token}
        response = self.client.post(refresh_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_logout(self):
        # 1. Login
        login_url = reverse('token_obtain_pair')
        login_data = {'nic': 'existinguser123', 'password': 'password123'}
        login_response = self.client.post(login_url, login_data, format='json')
        access_token = login_response.data['access']
        refresh_token = login_response.data['refresh']

        # 2. Logout
        logout_url = reverse('auth_logout')
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + access_token)
        data = {'refresh': refresh_token}
        response = self.client.post(logout_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_book_default_availability(self):
        url = reverse('book-list-cbv')
        data = {
            "title": "New Book",
            "author": "Author",
            "price": 100.00
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['in_stock'])
