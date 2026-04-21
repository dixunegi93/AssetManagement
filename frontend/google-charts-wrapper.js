/**
 * Google Charts Wrapper - Shared configuration and utilities
 * Centralizes chart styling, colors, and common options for easy maintenance
 */

// Wait for Google Charts library to load
const loadGoogleChartsPromise = new Promise((resolve) => {
  google.charts.load('current', { packages: ['corechart'] });
  google.charts.setOnLoadCallback(resolve);
});

/**
 * Color palette matching dashboard theme
 */
const chartColors = {
  primary: '#1f7a63',      // accent
  secondary: '#c26a2d',    // accent-2
  danger: '#b44747',       // danger
  palette: [
    '#1f7a63',
    '#c26a2d',
    '#d4a43a',
    '#6b8e7a',
    '#9b5b7a',
    '#4e7ca1',
    '#b44747',
    '#7e6aa2'
  ]
};

/**
 * Common chart options
 */
const commonOptions = {
  legend: { position: 'none', textStyle: { fontSize: 12, color: '#5c6d66' } },
  backgroundColor: 'transparent',
  tooltip: { 
    isHtml: true,
    textStyle: { fontSize: 12, bold: false }
  },
  fontName: 'Georgia, "Times New Roman", serif',
  fontSize: 12,
  hAxis: {
    textStyle: { color: '#5c6d66', fontSize: 11 },
    gridlines: { color: 'transparent' }
  },
  vAxis: {
    textStyle: { color: '#5c6d66', fontSize: 11 },
    gridlines: { color: '#ebe3d4' }
  }
};

/**
 * Draw a column chart (Net Worth MoM)
 * @param {string} elementId - Container element ID
 * @param {Array} data - Array of {month, value} objects
 */
async function drawBarChart(elementId, data) {
  await loadGoogleChartsPromise;

  if (!data.length) return;

  // Format data for Google Charts
  const chartData = google.visualization.arrayToDataTable([
    ['Month', 'Change', { role: 'style' }],
    ...data.map(point => {
      const color = point.value >= 0 ? chartColors.primary : chartColors.danger;
      // Extract month abbreviation from date string (YYYY-MM format)
      const monthAbbr = point.month.slice(5, 7) + '/' + point.month.slice(2, 4);
      return [monthAbbr, point.value, color];
    })
  ]);

  const options = {
    ...commonOptions,
    legend: { position: 'none' },
    hAxis: {
      ...commonOptions.hAxis,
      textStyle: { color: '#5c6d66', fontSize: 11 }
    },
    vAxis: {
      ...commonOptions.vAxis,
      format: '$#,###'
    },
    bar: { groupWidth: '75%' },
    tooltip: { trigger: 'focus', format: '$#,###' }
  };

  const chart = new google.visualization.ColumnChart(document.getElementById(elementId));
  chart.draw(chartData, options);
}

/**
 * Draw a pie chart (Total Asset Breakdown)
 * @param {string} elementId - Container element ID
 * @param {Array} items - Array of {name, value, color, share} objects
 */
async function drawPieChart(elementId, items) {
  await loadGoogleChartsPromise;

  if (!items.length) return;

  // Format data for Google Charts
  const chartData = google.visualization.arrayToDataTable([
    ['Asset', 'Value'],
    ...items.map(item => [item.name, item.value])
  ]);

  const options = {
    ...commonOptions,
    pieHole: 0.4,  // Creates donut effect
    colors: items.map(item => item.color),
    legend: { 
      position: 'right',
      textStyle: { fontSize: 11, color: '#5c6d66' }
    },
    pieSliceText: 'percentage',
    tooltip: { format: '$#,###' },
    slices: items.reduce((slices, item, idx) => {
      slices[idx] = { textStyle: { fontSize: 11, bold: false } };
      return slices;
    }, {})
  };

  const chart = new google.visualization.PieChart(document.getElementById(elementId));
  chart.draw(chartData, options);

  // Add center label for total value
  renderPieCenter(elementId, items);
}

/**
 * Render center label for pie/donut chart showing total value
 * @param {string} elementId - Container element ID
 * @param {Array} items - Array of items with value property
 */
function renderPieCenter(elementId, items) {
  const container = document.getElementById(elementId);
  let centerLabel = container.querySelector('.pie-center-label');
  
  if (!centerLabel) {
    centerLabel = document.createElement('div');
    centerLabel.className = 'pie-center-label';
    centerLabel.style.position = 'absolute';
    centerLabel.style.top = '50%';
    centerLabel.style.left = '50%';
    centerLabel.style.transform = 'translate(-50%, -50%)';
    centerLabel.style.textAlign = 'center';
    centerLabel.style.pointerEvents = 'none';
    centerLabel.style.fontFamily = 'Georgia, "Times New Roman", serif';
    centerLabel.style.fontSize = '12px';
    centerLabel.style.color = '#5c6d66';
    container.parentElement.style.position = 'relative';
    container.parentElement.appendChild(centerLabel);
  }

  const total = items.reduce((sum, item) => sum + item.value, 0);
  const currency = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0
  });

  centerLabel.innerHTML = `
    <div style="font-size: 11px; margin-bottom: 2px;">Total Assets</div>
    <div style="font-size: 14px; font-weight: 700; color: #21312b;">${currency.format(total)}</div>
  `;
}

/**
 * Draw a horizontal bar chart (Allocation Snapshot)
 * @param {string} elementId - Container element ID
 * @param {Array} data - Array of {label, percentage} objects
 */
async function drawAllocationChart(elementId, data) {
  await loadGoogleChartsPromise;

  if (!data.length) return;

  // Format data for Google Charts
  const chartData = google.visualization.arrayToDataTable([
    ['Category', 'Percentage', { role: 'style' }],
    ...data.map(item => [
      item.label,
      item.percentage,
      chartColors.palette[Math.floor(Math.random() * chartColors.palette.length)]
    ])
  ]);

  const options = {
    ...commonOptions,
    legend: { position: 'none' },
    hAxis: {
      ...commonOptions.hAxis,
      minValue: 0,
      maxValue: 100,
      format: '0"%"'
    },
    vAxis: {
      ...commonOptions.vAxis,
      textStyle: { color: '#5c6d66', fontSize: 12 }
    },
    bar: { groupWidth: '75%' },
    tooltip: { format: '0.0"%"' },
    colors: [chartColors.primary]
  };

  const chart = new google.visualization.BarChart(document.getElementById(elementId));
  chart.draw(chartData, options);
}

// Export functions for use in HTML
window.GoogleChartsWrapper = {
  drawBarChart,
  drawPieChart,
  drawAllocationChart
};
