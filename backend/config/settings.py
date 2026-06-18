from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / 'data'
DB_PATH = DATA_DIR / 'app.db'
REPORTS_DIR = PROJECT_ROOT / 'output' / 'reports'
ARTIFACTS_DIR = PROJECT_ROOT / 'output' / 'artifacts'
LOG_DIR = PROJECT_ROOT / 'logs'

# 服务器配置
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 18900

# 允许跨域来源（Electron 桌面端）
CORS_ORIGINS = ['*']
