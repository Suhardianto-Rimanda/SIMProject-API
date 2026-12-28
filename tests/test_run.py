import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Menjalankan run.py tanpa benar-benar membuka port, lalu mencetak nilai debug-nya
CODE = '''
import runpy
from unittest.mock import patch
with patch('flask.Flask.run') as run:
    runpy.run_path('run.py', run_name='__main__')
print(run.call_args.kwargs['debug'])
'''


class DebugModeTest(unittest.TestCase):
    def debug_mode(self, flask_env, flask_debug):
        env = {**os.environ, 'FLASK_ENV': flask_env, 'FLASK_DEBUG': flask_debug,
               'DATABASE_URL': 'sqlite://', 'SECRET_KEY': 'a' * 32, 'JWT_SECRET_KEY': 'b' * 32}
        result = subprocess.run([sys.executable, '-c', CODE], cwd=ROOT, env=env,
                                capture_output=True, text=True, check=True)
        return result.stdout.splitlines()[-1]

    def test_debug_is_off_by_default(self):
        self.assertEqual(self.debug_mode('development', ''), 'False')

    def test_debug_can_be_enabled_for_development(self):
        self.assertEqual(self.debug_mode('development', '1'), 'True')

    def test_debug_stays_off_in_production(self):
        self.assertEqual(self.debug_mode('production', '1'), 'False')


if __name__ == '__main__':
    unittest.main()
