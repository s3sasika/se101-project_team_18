function initCountdownTimer() {
  const target = document.querySelector('[data-countdown-target]');
  if (!target) return;

  const timeEl = target.querySelector('[data-countdown-time]');
  const targetDateString = target.dataset.countdownTarget;
  if (!timeEl || !targetDateString) return;

  const targetDate = new Date(`${targetDateString}T23:59:59`);
  if (Number.isNaN(targetDate.getTime())) return;

  const render = () => {
    const now = new Date();
    const diffMs = targetDate.getTime() - now.getTime();
    if (diffMs <= 0) {
      timeEl.textContent = 'Due';
      timeEl.setAttribute('aria-label', 'Due now');
      return;
    }
    const totalSeconds = Math.floor(diffMs / 1000);
    const days = Math.floor(totalSeconds / 86400);
    const hours = Math.floor((totalSeconds % 86400) / 3600);
    const minutes = Math.floor((totalSeconds % 3600) / 60);
    const seconds = totalSeconds % 60;
    timeEl.textContent = `${days}d ${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    timeEl.setAttribute('aria-label', `${days} days, ${hours} hours, ${minutes} minutes, ${seconds} seconds remaining`);
  };

  render();
  setInterval(render, 1000);
}

function initExports() {
  const statusEl = document.querySelector('[data-export-status]');
  const announce = (text) => {
    if (statusEl) {
      statusEl.textContent = text;
    }
  };
  document.querySelectorAll('[data-export]').forEach((button) => {
    button.addEventListener('click', async () => {
      const fmt = button.dataset.export;
      if (!fmt) return;
      button.disabled = true;
      announce(`Preparing ${fmt.toUpperCase()} export...`);
      try {
        const response = await fetch(`/export/${fmt}`);
        if (!response.ok) {
          throw new Error(`Export failed (${response.status})`);
        }
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const anchor = document.createElement('a');
        anchor.href = url;
        anchor.download = fmt === 'csv' ? 'tasks_export.csv' : 'tasks_export.json';
        document.body.appendChild(anchor);
        anchor.click();
        anchor.remove();
        URL.revokeObjectURL(url);
        announce(`Downloaded ${fmt.toUpperCase()} export.`);
      } catch (err) {
        console.error(err);
        announce('Export failed. Try again once the database is connected.');
      } finally {
        button.disabled = false;
      }
    });
  });
}

document.addEventListener('DOMContentLoaded', () => {
  initCountdownTimer();
  initExports();
});
