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

function setupCanvas(canvas, width, height) {
  const dpr = window.devicePixelRatio || 1;
  canvas.width = width * dpr;
  canvas.height = height * dpr;
  canvas.style.width = width + 'px';
  canvas.style.height = height + 'px';
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);
  return ctx;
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
  const width = parseInt(canvas.getAttribute('width')) || 240;
  const height = parseInt(canvas.getAttribute('height')) || 240;
  const ctx = setupCanvas(canvas, width, height);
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
  const width = parseInt(canvas.getAttribute('width')) || 500;
  const paddingLeft = 120;
  const paddingRight = 60;
  const paddingY = 20;
  const rowHeight = 48;
  const barHeight = 24;
  const barRadius = 6;
  const height = Math.max(data.length * rowHeight + paddingY * 2, 140);
  const ctx = setupCanvas(canvas, width, height);
  ctx.clearRect(0, 0, width, height);

  if (!data.length) {
    drawEmptyState(ctx, width, height);
    return;
  }

  const maxValue = Math.max(...data.map(item => item.value || 0), 1);
  const barAreaWidth = width - paddingLeft - paddingRight;

  data.forEach((item, idx) => {
    const value = item.value || 0;
    const label = item.label || `Item ${idx + 1}`;
    const percent = value / maxValue;
    const rowY = paddingY + idx * rowHeight + rowHeight / 2;
    const barWidth = Math.max(barAreaWidth * percent, barRadius * 2);
    const barX = paddingLeft;
    const barY = rowY - barHeight / 2;

    // Background track with rounded corners
    ctx.fillStyle = 'rgba(30, 41, 59, 0.5)';
    roundRect(ctx, barX, barY, barAreaWidth, barHeight, barRadius);
    ctx.fill();

    // Gradient fill for the bar
    const gradient = ctx.createLinearGradient(barX, 0, barX + barWidth, 0);
    const baseColor = CHART_COLORS[idx % CHART_COLORS.length];
    gradient.addColorStop(0, baseColor);
    gradient.addColorStop(1, adjustBrightness(baseColor, 20));
    
    ctx.fillStyle = gradient;
    roundRect(ctx, barX, barY, barWidth, barHeight, barRadius);
    ctx.fill();

    // Subtle inner highlight
    ctx.fillStyle = 'rgba(255, 255, 255, 0.1)';
    roundRect(ctx, barX, barY, barWidth, barHeight / 2, barRadius);
    ctx.fill();

    // Month label
    ctx.font = '600 14px "Inter", system-ui, sans-serif';
    ctx.fillStyle = '#e2e8f0';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    ctx.fillText(label, paddingLeft - 16, rowY);

    // Value label
    ctx.font = '700 14px "Inter", system-ui, sans-serif';
    ctx.fillStyle = baseColor;
    ctx.textAlign = 'left';
    ctx.fillText(`${value}`, paddingLeft + barAreaWidth + 12, rowY);
  });
}

// Helper function to draw rounded rectangles
function roundRect(ctx, x, y, width, height, radius) {
  ctx.beginPath();
  ctx.moveTo(x + radius, y);
  ctx.lineTo(x + width - radius, y);
  ctx.quadraticCurveTo(x + width, y, x + width, y + radius);
  ctx.lineTo(x + width, y + height - radius);
  ctx.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
  ctx.lineTo(x + radius, y + height);
  ctx.quadraticCurveTo(x, y + height, x, y + height - radius);
  ctx.lineTo(x, y + radius);
  ctx.quadraticCurveTo(x, y, x + radius, y);
  ctx.closePath();
}

// Helper function to adjust color brightness
function adjustBrightness(hex, percent) {
  const num = parseInt(hex.replace('#', ''), 16);
  const amt = Math.round(2.55 * percent);
  const R = Math.min(255, (num >> 16) + amt);
  const G = Math.min(255, ((num >> 8) & 0x00FF) + amt);
  const B = Math.min(255, (num & 0x0000FF) + amt);
  return '#' + (0x1000000 + R * 0x10000 + G * 0x100 + B).toString(16).slice(1);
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
