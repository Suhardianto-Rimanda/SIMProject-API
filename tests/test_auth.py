import os
import unittest
from unittest.mock import patch

# Diisi sebelum import app supaya tes tidak pernah menyentuh database asli di .env
os.environ['DATABASE_URL'] = 'sqlite://'
os.environ['SECRET_KEY'] = 'kunci-khusus-tes-' + 'a' * 32
os.environ['JWT_SECRET_KEY'] = 'kunci-khusus-tes-' + 'b' * 32

from app import create_app
from app.extensions import db
from app.models import User
from config import DevelopmentConfig


class AuthTest(unittest.TestCase):
    def setUp(self):
        self.app = create_app('development')
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()

    def create_admin(self, username='bos', password='rahasia'):
        return self.app.test_cli_runner().invoke(
            args=['auth', 'create-admin', '--username', username, '--password', password])

    def headers(self, username, password='rahasia'):
        response = self.client.post('/auth/login', json={'username': username, 'password': password})
        self.assertEqual(response.status_code, 200)
        return {'Authorization': 'Bearer ' + response.get_json()['access_token']}

    def register(self, role, headers=None, username='baru'):
        return self.client.post('/auth/register', headers=headers, json={
            'username': username, 'password': 'rahasia', 'role': role})

    def count_users(self):
        with self.app.app_context():
            return User.query.count()

    def test_register_without_login_is_rejected(self):
        for role in ('admin', 'cashier', 'kitchen'):
            self.assertEqual(self.register(role).status_code, 401)
        self.assertEqual(self.count_users(), 0)

    def test_staff_cannot_register_an_admin(self):
        self.create_admin()
        for role in ('cashier', 'kitchen'):
            self.assertEqual(self.register(role, self.headers('bos'), role).status_code, 201)
            self.assertEqual(self.register('admin', self.headers(role)).status_code, 403)
        self.assertEqual(self.count_users(), 3)

    def test_admin_can_register_staff_with_a_valid_role(self):
        self.create_admin()
        headers = self.headers('bos')
        self.assertEqual(self.register('owner', headers).status_code, 400)
        self.assertEqual(self.register('cashier', headers).status_code, 201)
        self.assertEqual(self.register('cashier', headers).status_code, 409)
        self.assertEqual(self.client.get('/sales/menu', headers=self.headers('baru')).status_code, 200)

    def test_create_admin_command(self):
        self.assertEqual(self.create_admin().exit_code, 0)
        self.assertEqual(self.client.get('/admin/users', headers=self.headers('bos')).status_code, 200)
        self.assertNotEqual(self.create_admin().exit_code, 0)
        self.assertEqual(self.count_users(), 1)

    def test_app_refuses_to_start_without_secret_keys(self):
        for key in ('SECRET_KEY', 'JWT_SECRET_KEY'):
            for value in (None, ''):
                with patch.object(DevelopmentConfig, key, value):
                    with self.assertRaisesRegex(RuntimeError, key):
                        create_app('development')


if __name__ == '__main__':
    unittest.main()
