// ── Results page – reads data from sessionStorage ─────────────────────────

document.addEventListener('DOMContentLoaded', () => {
  const raw = sessionStorage.getItem('dpResults');
  if (!raw) {
    document.body.innerHTML = `
      <div style="text-align:center;padding:4rem;font-family:sans-serif">
        <h2>No results found.</h2>
        <p>Please <a href="/">upload a file</a> first.</p>
      </div>`;
    return;
  }

  const data = JSON.parse(raw);
  const { info, summary, preview, test_results, null_counts } = data;

  // ── File info stats ───────────────────────────────────────────────────────
  const passed = test_results.filter(t => t.passed).length;
  document.getElementById('statFilename').textContent = info.filename;
  document.getElementById('statRows').textContent     = info.rows.toLocaleString();
  document.getElementById('statCols').textContent     = info.columns;
  document.getElementById('statPass').textContent     = `${passed}/10`;
  document.getElementById('heroSubtitle').textContent =
    `${info.filename} — ${info.rows} rows · ${info.columns} columns · ${passed}/10 tests passed`;

  // ── Progress bar ──────────────────────────────────────────────────────────
  document.getElementById('scoreText').textContent  = `${passed}/10`;
  document.getElementById('progressFill').style.width = `${passed * 10}%`;

  const fillEl = document.getElementById('progressFill');
  if (passed >= 8)      fillEl.style.background = 'linear-gradient(135deg,#27ae60,#2ecc71)';
  else if (passed >= 5) fillEl.style.background = 'linear-gradient(135deg,#f39c12,#f1c40f)';
  else                  fillEl.style.background = 'linear-gradient(135deg,#e74c3c,#c0392b)';

  // ── Test results grid ─────────────────────────────────────────────────────
  const testGrid = document.getElementById('testGrid');
  test_results.forEach(t => {
    const div = document.createElement('div');
    div.className = `test-item ${t.passed ? 'pass' : 'fail'}`;
    div.innerHTML = `
      <div class="test-icon">
        <i class="fas fa-${t.passed ? 'check-circle' : 'times-circle'}"></i>
      </div>
      <div class="test-info">
        <h4>${t.name}</h4>
        <p>${t.detail}</p>
      </div>
      <span class="test-badge ${t.passed ? 'badge-pass' : 'badge-fail'}">${t.status}</span>
    `;
    testGrid.appendChild(div);
  });

  // ── Pie chart ─────────────────────────────────────────────────────────────
  const failed = 10 - passed;
  new Chart(document.getElementById('pieChart').getContext('2d'), {
    type: 'doughnut',
    data: {
      labels: ['Passed', 'Failed'],
      datasets: [{
        data: [passed, failed],
        backgroundColor: ['#27ae60', '#e74c3c'],
        borderWidth: 0,
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: 'bottom' }
      }
    }
  });

  // ── Null bar chart ────────────────────────────────────────────────────────
  const nullLabels = Object.keys(null_counts);
  const nullValues = Object.values(null_counts);
  new Chart(document.getElementById('nullChart').getContext('2d'), {
    type: 'bar',
    data: {
      labels: nullLabels,
      datasets: [{
        label: 'Missing Values',
        data: nullValues,
        backgroundColor: nullValues.map(v => v === 0 ? '#27ae60' : '#e74c3c'),
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } }
    }
  });

  // ── Summary stats table ───────────────────────────────────────────────────
  if (Object.keys(summary).length > 0) {
    document.getElementById('summarySection').style.display = 'block';
    const tbody = document.getElementById('summaryBody');
    for (const [col, stats] of Object.entries(summary)) {
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><strong>${col}</strong></td>
        <td>${stats.mean}</td>
        <td>${stats.min}</td>
        <td>${stats.max}</td>
        <td>${stats.nulls === 0
            ? '<span style="color:#27ae60;font-weight:600">0</span>'
            : `<span style="color:#e74c3c;font-weight:600">${stats.nulls}</span>`}</td>
      `;
      tbody.appendChild(tr);
    }
  }

  // ── Data preview table ────────────────────────────────────────────────────
  if (preview.length > 0) {
    document.getElementById('previewSection').style.display = 'block';
    const cols = Object.keys(preview[0]);

    // Header
    const thead = document.getElementById('previewHead');
    const hrow  = document.createElement('tr');
    cols.forEach(c => { const th = document.createElement('th'); th.textContent = c; hrow.appendChild(th); });
    thead.appendChild(hrow);

    // Rows
    const tbody = document.getElementById('previewBody');
    preview.forEach(row => {
      const tr = document.createElement('tr');
      cols.forEach(c => {
        const td = document.createElement('td');
        td.textContent = row[c] === '' ? '—' : row[c];
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
  }
});
