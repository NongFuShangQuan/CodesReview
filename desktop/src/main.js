const { app, BrowserWindow } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const http = require('http');

const ROOT = path.resolve(__dirname, '../../');
const PYTHON = path.join(ROOT, '.venv/Scripts/python.exe');
const BACKEND_URL = 'http://127.0.0.1:18900/api/health';
const BACKEND_TIMEOUT_MS = 30_000; // 30 秒超时
const POLL_INTERVAL_MS = 300;
let serverProc = null;

function startBackend() {
  serverProc = spawn(PYTHON, ['-m', 'uvicorn', 'backend.app:app', '--host', '127.0.0.1', '--port', '18900'], {
    cwd: ROOT,
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  serverProc.stdout?.on('data', (d) => console.log(`[backend] ${d}`));
  serverProc.stderr?.on('data', (d) => console.error(`[backend] ${d}`));

  // 后端进程意外退出时记录日志
  serverProc.on('exit', (code, signal) => {
    console.error(`[backend] 进程退出: code=${code}, signal=${signal}`);
    serverProc = null;
  });
}

function waitForBackend() {
  return new Promise((resolve, reject) => {
    const start = Date.now();
    const check = () => {
      if (Date.now() - start > BACKEND_TIMEOUT_MS) {
        reject(new Error(`后端启动超时（${BACKEND_TIMEOUT_MS / 1000} 秒），请检查 Python 环境`));
        return;
      }
      http.get(BACKEND_URL, (res) => {
        if (res.statusCode === 200) resolve();
        else setTimeout(check, POLL_INTERVAL_MS);
      }).on('error', () => setTimeout(check, POLL_INTERVAL_MS));
    };
    check();
  });
}

async function createWindow() {
  const win = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
    },
  });
  await win.loadFile(path.join(__dirname, 'renderer/index.html'));
}

app.whenReady().then(async () => {
  startBackend();
  try {
    await waitForBackend();
    await createWindow();
  } catch (err) {
    console.error('[main]', err.message);
    // 超时后仍打开窗口，让用户看到错误信息
    await createWindow();
  }
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});

app.on('before-quit', () => {
  if (serverProc) {
    serverProc.kill();
    serverProc = null;
  }
});
