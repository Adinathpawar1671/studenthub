import os
import tempfile
from pathlib import Path
_test_dir = tempfile.TemporaryDirectory()
os.environ['DATABASE_URL'] = 'sqlite:///' + str(Path(_test_dir.name) / 'test.db')
os.environ['UPLOAD_DIR'] = str(Path(_test_dir.name) / 'uploads')
os.environ['ENVIRONMENT'] = 'development'
os.environ['DEMO_SEED'] = 'true'
