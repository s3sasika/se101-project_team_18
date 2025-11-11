const CHART_COLORS = [
  '#5eead4',
  '#0ea5e9',
  '#f472b6',
  '#facc15',
  '#34d399',
  '#c084fc',
  '#f97316',
  '#a3e635'
];

function parseSource(element) {
  try {
    return JSON.parse(element.dataset.source || '[]');
  } catch (err) {
    console.warn('Unable to parse chart dataset', err);
    return [];
  }
}

function renderChart(element) {
  const type = element.dataset.chart;
  if (type === 'pie') {
    drawPie(element);
  } else if (type === 'bars') {
    drawBars(element);
  }
}

function drawPie(element) {
  const data = parseSource(element);
  const canvas = element.querySelector('canvas');
  if (!canvas) {
    return;
  }
  const ctx = canvas.getContext('2d');
  const { width, height } = canvas;
  ctx.clearRect(0, 0, width, height);

  if (!data.length) {
    drawEmptyState(ctx, width, height);
    paintLegend(element, data);
    return;
  }

  const total = data.reduce((sum, item) => sum + (item.value || 0), 0) || 1;
  const radius = Math.min(width, height) / 2 - 6;
  const centerX = width / 2;
  const centerY = height / 2;
  let startAngle = -Math.PI / 2;

  data.forEach((item, idx) => {
    const value = item.value || 0;
    const slice = (value / total) * Math.PI * 2;
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, radius, startAngle, startAngle + slice);
    ctx.closePath();
    ctx.fillStyle = CHART_COLORS[idx % CHART_COLORS.length];
    ctx.fill();
    startAngle += slice;
  });

  paintLegend(element, data);
}

function drawBars(element) {
  const data = parseSource(element);
  const canvas = element.querySelector('canvas');
  if (!canvas) {
    return;
  }
  const ctx = canvas.getContext('2d');
  const width = canvas.width;
  const paddingX = 110;
  const paddingY = 24;
  const rowHeight = 42;
  const barHeight = 18;
  const baselineHeight = Math.max(data.length * rowHeight + paddingY * 2, 140);
  if (canvas.height !== baselineHeight) {
    canvas.height = baselineHeight;
  }
  const height = canvas.height;
  ctx.clearRect(0, 0, width, height);

  if (!data.length) {
    drawEmptyState(ctx, width, height);
    return;
  }

  const maxValue = Math.max(...data.map(item => item.value || 0), 1);
  ctx.font = '13px "Inter", system-ui, sans-serif';
  ctx.textBaseline = 'middle';

  data.forEach((item, idx) => {
    const value = item.value || 0;
    const label = item.label || `Item ${idx + 1}`;
    const percent = value / maxValue;
    const rowY = paddingY + idx * rowHeight;
    const barWidth = Math.max((width - paddingX - 30) * percent, 4);

    ctx.fillStyle = 'rgba(15, 23, 42, 0.6)';
    ctx.fillRect(paddingX, rowY - barHeight / 2, width - paddingX - 20, barHeight);

    ctx.fillStyle = CHART_COLORS[idx % CHART_COLORS.length];
    ctx.fillRect(paddingX, rowY - barHeight / 2, barWidth, barHeight);

    ctx.fillStyle = '#e2e8f0';
    ctx.textAlign = 'left';
    ctx.fillText(label, 0, rowY);

    ctx.fillStyle = '#94a3b8';
    ctx.textAlign = 'right';
    ctx.fillText(`${value}`, width - 20, rowY);
  });
}

function drawEmptyState(ctx, width, height) {
  ctx.fillStyle = '#94a3b8';
  ctx.font = '14px "Inter", system-ui, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('No data yet', width / 2, height / 2);
}

function paintLegend(element, data) {
  const card = element.closest('.chart-card');
  if (!card) {
    return;
  }
  const legendItems = card.querySelectorAll('.chart-legend li');
  legendItems.forEach((item, idx) => {
    const color = CHART_COLORS[idx % CHART_COLORS.length];
    item.style.setProperty('--swatch-color', color);
    const datum = data[idx];
    if (datum) {
      const valueTarget = item.querySelector('[data-chart-value]');
      if (valueTarget) {
        valueTarget.textContent = datum.value;
      }
      const percentTarget = item.querySelector('[data-chart-percent]');
      if (percentTarget) {
        percentTarget.textContent = `${datum.percent || 0}%`;
      }
    }
  });
}

function initChartToggles() {
  document.querySelectorAll('[data-chart-toggle]').forEach(select => {
    const datasetMap = (() => {
      try {
        return JSON.parse(select.dataset.datasets || '{}');
      } catch (err) {
        console.warn('Unable to parse chart datasets', err);
        return {};
      }
    })();
    const targetId = select.dataset.chartToggle;
    const target = document.getElementById(targetId);
    if (!target) {
      return;
    }
    select.addEventListener('change', () => {
      const nextData = datasetMap[select.value] || [];
      target.dataset.source = JSON.stringify(nextData);
      renderChart(target);
    });
  });
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-chart]').forEach(renderChart);
  initChartToggles();
});
