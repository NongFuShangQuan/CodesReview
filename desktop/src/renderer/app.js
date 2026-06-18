const API = 'http://127.0.0.1:18900/api';

const pathInput = document.getElementById('path');
const reviewBtn = document.getElementById('review');
const statusEl = document.getElementById('status');
const outputEl = document.getElementById('output');

async function safeFetch(url, options) {
  const res = await fetch(url, options);
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
  return data;
}

reviewBtn.addEventListener('click', async () => {
  const target = pathInput.value.trim();
  if (!target) {
    statusEl.textContent = '请先输入目标路径';
    return;
  }

  // 禁用按钮，防止重复提交
  reviewBtn.disabled = true;
  reviewBtn.textContent = '审查中...';
  statusEl.textContent = '正在提交审查任务，请稍候...';
  outputEl.textContent = '';

  try {
    const task = await safeFetch(`${API}/reviews`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        target_path: target,
        dimensions: ['bug', 'security', 'performance', 'style', 'architecture', 'maintainability'],
      }),
    });

    statusEl.textContent = `审查完成，问题数：${task.issues_count}`;

    const report = await safeFetch(`${API}/reviews/${task.review_id}/report`);
    outputEl.textContent = report.markdown;
  } catch (err) {
    statusEl.textContent = '审查失败';
    outputEl.textContent = `错误: ${err.message}`;
  } finally {
    reviewBtn.disabled = false;
    reviewBtn.textContent = '开始审查';
  }
});
