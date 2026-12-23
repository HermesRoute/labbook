// --- Dashboard ---
async function renderDashboard(container) {
    container.innerHTML = '<h1 class="page-title">Labbook Dashboard</h1>';

    // Stat cards
    const [heatmapData, trendsData, hoursByRef, certs] = await Promise.all([
        apiGet('/api/sessions/heatmap'),
        apiGet('/api/stats/trends'),
        apiGet('/api/stats/hours_by_ref'),
        apiGet('/api/certs'),
    ]);

    const activeCerts = certs.filter(c => c.status !== 'completed');
    const streak = calculateStreak(heatmapData);
    const weeklyHours = calculateWeeklyHours(trendsData);
    const monthlyHours = calculateMonthlyHours(trendsData);

    container.innerHTML += `
        <div class="stats-row">
            <div class="stat-card">
                <div class="stat-label">Streak</div>
                <div class="stat-value">${streak} days</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">This week</div>
                <div class="stat-value">${weeklyHours}h</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">This month</div>
                <div class="stat-value">${monthlyHours}h</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Active certs</div>
                <div class="stat-value">${activeCerts.length}</div>
            </div>
        </div>
        <hr class="divider">
        <h2 class="section-title">Activity heatmap</h2>
        <div id="heatmap-area"></div>
        <hr class="divider">
        <div class="charts-row">
            <div>
                <h2 class="section-title">Hours by certification/project</h2>
                <div class="chart-container" id="bar-chart"></div>
            </div>
            <div>
                <h2 class="section-title">Weekly trends</h2>
                <div class="chart-container" id="line-chart"></div>
            </div>
        </div>
    `;

    renderHeatmap(document.getElementById('heatmap-area'), heatmapData);
    renderBarChart(document.getElementById('bar-chart'), hoursByRef);
    renderLineChart(document.getElementById('line-chart'), trendsData);
}

function calculateStreak(data) {
    let streak = 0;
    const today = new Date();
    while (true) {
        const d = new Date(today);
        d.setDate(d.getDate() - streak);
        const key = d.toISOString().split('T')[0];
        if (data[key] && data[key] > 0) {
            streak++;
        } else {
            break;
        }
    }
    return streak;
}

function calculateWeeklyHours(trends) {
    const today = new Date();
    const dayOfWeek = today.getDay() === 0 ? 6 : today.getDay() - 1;
    const monday = new Date(today);
    monday.setDate(today.getDate() - dayOfWeek);
    const mondayStr = monday.toISOString().split('T')[0];
    const year = monday.getFullYear();
    const weekNum = getWeekNumber(monday);
    const weekStr = `${year}-W${String(weekNum).padStart(2, '0')}`;

    const match = trends.find(t => t.week === weekStr);
    return match ? match.hours : 0;
}

function calculateMonthlyHours(trends) {
    const today = new Date();
    const year = today.getFullYear();
    const month = today.getMonth();
    let total = 0;
    for (const t of trends) {
        const parts = t.week.split('-W');
        const weekYear = parseInt(parts[0]);
        const weekNum = parseInt(parts[1]);
        const weekDate = getDateFromWeek(weekYear, weekNum);
        if (weekDate.getFullYear() === year && weekDate.getMonth() === month) {
            total += t.hours;
        }
    }
    return Math.round(total * 10) / 10;
}

function getWeekNumber(d) {
    const date = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
    const dayNum = date.getUTCDay() || 7;
    date.setUTCDate(date.getUTCDate() + 4 - dayNum);
    const yearStart = new Date(Date.UTC(date.getUTCFullYear(), 0, 1));
    return Math.ceil(((date - yearStart) / 86400000 + 1) / 7);
}

function getDateFromWeek(year, week) {
    const jan1 = new Date(year, 0, 1);
    const days = (week - 1) * 7;
    return new Date(jan1.getTime() + days * 86400000);
}

function renderHeatmap(container, data) {
    const today = new Date();
    const dayOfWeek = today.getDay() === 0 ? 6 : today.getDay() - 1;
    const thisMonday = new Date(today);
    thisMonday.setDate(today.getDate() - dayOfWeek);
    const start = new Date(thisMonday);
    start.setDate(start.getDate() - 51 * 7);

    const colors = ['#161b22', '#0e4429', '#006d32', '#26a641', '#39d353'];

    // Find max for scaling
    let maxHours = 0;
    for (const val of Object.values(data)) {
        if (val > maxHours) maxHours = val;
    }
    if (maxHours === 0) maxHours = 1;

    // Month labels
    const monthLabelsHtml = [];
    let lastMonth = -1;
    for (let week = 0; week < 52; week++) {
        const d = new Date(start);
        d.setDate(d.getDate() + week * 7);
        if (d.getMonth() !== lastMonth) {
            const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
            monthLabelsHtml.push(`<span class="heatmap-month-label" style="width: ${14 + 3}px; position: relative;">${months[d.getMonth()]}</span>`);
            lastMonth = d.getMonth();
        } else {
            monthLabelsHtml.push(`<span class="heatmap-month-label" style="width: ${14 + 3}px;"></span>`);
        }
    }

    // Build grid
    let cellsHtml = '';
    for (let week = 0; week < 52; week++) {
        for (let day = 0; day < 7; day++) {
            const d = new Date(start);
            d.setDate(d.getDate() + week * 7 + day);
            const key = d.toISOString().split('T')[0];
            const hours = data[key] || 0;
            let colorIdx = 0;
            if (hours > 0) {
                const ratio = hours / maxHours;
                if (ratio <= 0.25) colorIdx = 1;
                else if (ratio <= 0.5) colorIdx = 2;
                else if (ratio <= 0.75) colorIdx = 3;
                else colorIdx = 4;
            }
            cellsHtml += `<div class="heatmap-cell" style="background:${colors[colorIdx]}" title="${key}: ${hours}h"></div>`;
        }
    }

    const dayLabels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

    container.innerHTML = `
        <div class="heatmap-month-labels">${monthLabelsHtml.join('')}</div>
        <div class="heatmap-wrapper">
            <div class="heatmap-day-labels">
                ${dayLabels.map(d => `<span>${d}</span>`).join('')}
            </div>
            <div class="heatmap-grid">${cellsHtml}</div>
        </div>
        <div class="heatmap-legend">
            <span>Less</span>
            ${colors.map(c => `<div class="heatmap-legend-cell" style="background:${c}"></div>`).join('')}
            <span>More</span>
        </div>
    `;
}

function renderBarChart(container, data) {
    if (!data || data.length === 0) {
        container.innerHTML = '<div class="alert alert-info">No study sessions logged yet.</div>';
        return;
    }

    const colors = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647'];
    const maxHours = Math.max(...data.map(d => d.hours));

    let html = '';
    data.forEach((item, i) => {
        const width = maxHours > 0 ? (item.hours / maxHours) * 100 : 0;
        html += `
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                <span style="width: 80px; text-align: right; font-size: 0.8125rem; color: #9ca3af; flex-shrink: 0;">${item.ref_name}</span>
                <div style="flex: 1; height: 24px; background: rgba(255,255,255,0.05); border-radius: 4px; overflow: hidden;">
                    <div style="height: 100%; width: ${width}%; background: ${colors[i % colors.length]}; border-radius: 4px; transition: width 0.3s;"></div>
                </div>
                <span style="font-size: 0.8125rem; color: #9ca3af; width: 50px; flex-shrink: 0;">${item.hours}h</span>
            </div>
        `;
    });
    container.innerHTML = html;
}

function renderLineChart(container, data) {
    if (!data || data.length === 0) {
        container.innerHTML = '<div class="alert alert-info">No trends data yet.</div>';
        return;
    }

    const maxHours = Math.max(...data.map(d => d.hours));
    const height = 250;
    const width = container.clientWidth || 500;
    const padding = { top: 20, right: 20, bottom: 40, left: 50 };
    const plotW = width - padding.left - padding.right;
    const plotH = height - padding.top - padding.bottom;

    const points = data.map((d, i) => ({
        x: padding.left + (data.length === 1 ? plotW / 2 : (i / (data.length - 1)) * plotW),
        y: padding.top + plotH - (maxHours > 0 ? (d.hours / maxHours) * plotH : 0),
        label: d.week,
        hours: d.hours,
    }));

    const pathD = points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ');

    // Y-axis ticks
    const yTicks = [0, Math.round(maxHours / 2), Math.round(maxHours)];
    const yTicksHtml = yTicks.map(v => {
        const y = padding.top + plotH - (maxHours > 0 ? (v / maxHours) * plotH : 0);
        return `
            <line x1="${padding.left}" y1="${y}" x2="${padding.left + plotW}" y2="${y}" stroke="rgba(255,255,255,0.1)" />
            <text x="${padding.left - 8}" y="${y + 4}" fill="#9ca3af" font-size="11" text-anchor="end">${v}h</text>
        `;
    }).join('');

    // X-axis labels
    const step = Math.max(1, Math.floor(data.length / 5));
    const xLabelsHtml = points
        .filter((_, i) => i % step === 0 || i === points.length - 1)
        .map(p => `<text x="${p.x}" y="${height - 5}" fill="#9ca3af" font-size="11" text-anchor="middle">${p.label}</text>`)
        .join('');

    container.innerHTML = `
        <svg width="100%" height="${height}" viewBox="0 0 ${width} ${height}">
            ${yTicksHtml}
            <path d="${pathD}" fill="none" stroke="#257de0" stroke-width="2" />
            ${points.map(p => `<circle cx="${p.x}" cy="${p.y}" r="4" fill="#257de0"><title>${p.label}: ${p.hours}h</title></circle>`).join('')}
            ${xLabelsHtml}
        </svg>
    `;
}


// --- Log Session ---
async function renderLogSession(container) {
    container.innerHTML = '<h1 class="page-title">Log a session</h1>';

    const [certs, projects] = await Promise.all([
        apiGet('/api/certs'),
        apiGet('/api/projects'),
    ]);

    const activeCerts = certs.filter(c => c.status !== 'completed');
    const today = new Date().toISOString().split('T')[0];

    container.innerHTML += `
        <div id="log-alert"></div>
        <div class="form-group">
            <label class="form-label">Type</label>
            <div class="segmented-control" id="type-control">
                <button class="segmented-btn active" data-value="cert">Cert</button>
                <button class="segmented-btn" data-value="project">Project</button>
            </div>
        </div>
        <div class="form-group">
            <label class="form-label" id="ref-label">Select a cert</label>
            <select class="form-select" id="ref-name">
                ${activeCerts.map(c => `<option value="${c.name}">${c.name}</option>`).join('')}
            </select>
        </div>
        <div class="form-row">
            <div class="form-group">
                <label class="form-label">Date</label>
                <input type="date" class="form-input" id="session-date" value="${today}">
            </div>
            <div class="form-group">
                <label class="form-label">Hours</label>
                <input type="number" class="form-input" id="session-hours" min="0" step="0.5" value="1">
            </div>
        </div>
        <div class="form-group">
            <label class="form-label">Notes (optional)</label>
            <textarea class="form-textarea" id="session-notes" placeholder="What did you study?"></textarea>
        </div>
        <button class="btn btn-primary" id="submit-session">Log session</button>
    `;

    // Type toggle
    let sessionType = 'cert';
    document.querySelectorAll('#type-control .segmented-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('#type-control .segmented-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            sessionType = btn.dataset.value;
            const select = document.getElementById('ref-name');
            const label = document.getElementById('ref-label');
            if (sessionType === 'cert') {
                label.textContent = 'Select a cert';
                select.innerHTML = activeCerts.map(c => `<option value="${c.name}">${c.name}</option>`).join('');
            } else {
                label.textContent = 'Select a project';
                select.innerHTML = projects.map(p => `<option value="${p.name}">${p.name}</option>`).join('');
            }
        });
    });

    // Submit
    document.getElementById('submit-session').addEventListener('click', async () => {
        const result = await apiPost('/api/sessions', {
            date: document.getElementById('session-date').value,
            hours: parseFloat(document.getElementById('session-hours').value),
            type: sessionType,
            ref_name: document.getElementById('ref-name').value,
            notes: document.getElementById('session-notes').value || null,
        });
        const alertDiv = document.getElementById('log-alert');
        if (result.ok) {
            alertDiv.innerHTML = '<div class="alert alert-success">Session logged!</div>';
            document.getElementById('session-notes').value = '';
        } else {
            alertDiv.innerHTML = '<div class="alert alert-error">Failed to log session.</div>';
        }
    });
}


// --- Certifications ---
async function renderCertifications(container) {
    container.innerHTML = '<h1 class="page-title">Active Certifications</h1>';

    const [certs, hoursByRef] = await Promise.all([
        apiGet('/api/certs'),
        apiGet('/api/stats/hours_by_ref'),
    ]);

    const activeCerts = certs.filter(c => c.status !== 'completed');
    const hoursMap = {};
    hoursByRef.forEach(h => { hoursMap[h.ref_name] = h.hours; });

    if (activeCerts.length === 0) {
        container.innerHTML += '<div class="alert alert-info">No active certifications. Add one below.</div>';
    } else {
        activeCerts.forEach(cert => {
            const hours = hoursMap[cert.name] || 0;
            container.innerHTML += `
                <div class="card">
                    <div class="card-header">
                        <div>
                            <div class="card-title">${cert.name}</div>
                            <div class="card-meta">Category: ${cert.category} · Status: ${cert.status}</div>
                        </div>
                        <button class="btn btn-sm btn-success complete-cert" data-id="${cert.id}">Mark complete</button>
                    </div>
                    <div class="card-metric">
                        <div class="card-metric-item">
                            <div class="card-metric-value">${hours}</div>
                            <div class="card-metric-label">Hours logged</div>
                        </div>
                    </div>
                    ${cert.vendor_url ? `<a href="${cert.vendor_url}" target="_blank" class="link-btn">Vendor page ↗</a>` : ''}
                </div>
            `;
        });
    }

    // Add cert form
    container.innerHTML += `
        <hr class="divider">
        <h2 class="section-title">Add a certification</h2>
        <div id="cert-alert"></div>
        <div class="form-group">
            <label class="form-label">Cert name</label>
            <input type="text" class="form-input" id="cert-name" placeholder="e.g. RHCSA">
        </div>
        <div class="form-group">
            <label class="form-label">Category</label>
            <div class="segmented-control" id="cert-category-control">
                <button class="segmented-btn" data-value="ruckus">Ruckus</button>
                <button class="segmented-btn" data-value="non-ruckus">Non-ruckus</button>
            </div>
        </div>
        <div class="form-group">
            <label class="form-label">Vendor URL (optional)</label>
            <input type="text" class="form-input" id="cert-vendor-url" placeholder="https://...">
        </div>
        <div class="form-group">
            <label class="form-label">Start date (optional)</label>
            <input type="date" class="form-input" id="cert-start-date">
        </div>
        <button class="btn btn-primary" id="add-cert-btn">Add cert</button>
    `;

    // Category toggle
    let certCategory = '';
    document.querySelectorAll('#cert-category-control .segmented-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('#cert-category-control .segmented-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            certCategory = btn.dataset.value;
        });
    });

    // Complete buttons
    document.querySelectorAll('.complete-cert').forEach(btn => {
        btn.addEventListener('click', async () => {
            const id = btn.dataset.id;
            await apiPatch(`/api/certs/${id}`, {
                status: 'completed',
                completed_date: new Date().toISOString().split('T')[0],
            });
            renderCertifications(container);
        });
    });

    // Add cert
    document.getElementById('add-cert-btn').addEventListener('click', async () => {
        const name = document.getElementById('cert-name').value;
        const vendorUrl = document.getElementById('cert-vendor-url').value;
        const startDate = document.getElementById('cert-start-date').value;
        const alertDiv = document.getElementById('cert-alert');

        if (!name) {
            alertDiv.innerHTML = '<div class="alert alert-error">Name is required.</div>';
            return;
        }
        if (!certCategory) {
            alertDiv.innerHTML = '<div class="alert alert-error">Pick a category.</div>';
            return;
        }

        const result = await apiPost('/api/certs', {
            name,
            category: certCategory,
            vendor_url: vendorUrl || null,
            start_date: startDate || null,
        });

        if (result.ok) {
            renderCertifications(container);
        } else {
            alertDiv.innerHTML = '<div class="alert alert-error">Failed to add cert.</div>';
        }
    });
}


// --- Completed Certs ---
async function renderCompletedCerts(container) {
    container.innerHTML = '<h1 class="page-title">Completed Certifications</h1>';

    const [certs, hoursByRef] = await Promise.all([
        apiGet('/api/certs'),
        apiGet('/api/stats/hours_by_ref'),
    ]);

    const completedCerts = certs.filter(c => c.status === 'completed');
    const hoursMap = {};
    hoursByRef.forEach(h => { hoursMap[h.ref_name] = h.hours; });

    if (completedCerts.length === 0) {
        container.innerHTML += '<div class="alert alert-info">No completed certifications yet.</div>';
        return;
    }

    completedCerts.forEach(cert => {
        const hours = hoursMap[cert.name] || 0;
        let durationText = 'N/A';
        if (cert.start_date && cert.completed_date) {
            const start = new Date(cert.start_date);
            const end = new Date(cert.completed_date);
            const days = Math.round((end - start) / 86400000);
            durationText = `${days} days`;
        }

        container.innerHTML += `
            <div class="card">
                <div class="card-title">${cert.name}</div>
                <div class="card-meta">Category: ${cert.category}</div>
                <div class="metrics-row">
                    <div class="metric-box">
                        <div class="metric-box-value">${hours}</div>
                        <div class="metric-box-label">Hours studied</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-box-value">${durationText}</div>
                        <div class="metric-box-label">Duration</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-box-value">${cert.completed_date || 'N/A'}</div>
                        <div class="metric-box-label">Completed</div>
                    </div>
                </div>
                ${cert.vendor_url ? `<a href="${cert.vendor_url}" target="_blank" class="link-btn">Vendor page ↗</a>` : ''}
            </div>
        `;
    });
}


// --- Projects ---
async function renderProjects(container) {
    container.innerHTML = '<h1 class="page-title">Projects</h1>';

    const [projects, hoursByRef] = await Promise.all([
        apiGet('/api/projects'),
        apiGet('/api/stats/hours_by_ref'),
    ]);

    const hoursMap = {};
    hoursByRef.forEach(h => { hoursMap[h.ref_name] = h.hours; });

    if (projects.length === 0) {
        container.innerHTML += '<div class="alert alert-info">No projects. Add one below.</div>';
    } else {
        projects.forEach(project => {
            const hours = hoursMap[project.name] || 0;
            container.innerHTML += `
                <div class="card">
                    <div class="card-header">
                        <div>
                            <div class="card-title">${project.name}</div>
                            <div class="card-meta">${project.description} · Status: ${project.status}</div>
                        </div>
                        <label class="toggle">
                            <input type="checkbox" ${project.status === 'active' ? 'checked' : ''} class="toggle-project" data-id="${project.id}">
                            <span class="toggle-slider"></span>
                        </label>
                    </div>
                    <div class="card-metric">
                        <div class="card-metric-item">
                            <div class="card-metric-value">${hours}</div>
                            <div class="card-metric-label">Hours logged</div>
                        </div>
                    </div>
                    ${project.github_url ? `<a href="${project.github_url}" target="_blank" class="link-btn">GitHub ↗</a>` : ''}
                </div>
            `;
        });
    }

    // Add project form
    container.innerHTML += `
        <hr class="divider">
        <h2 class="section-title">Add a project</h2>
        <div id="project-alert"></div>
        <div class="form-group">
            <label class="form-label">Project name</label>
            <input type="text" class="form-input" id="project-name" placeholder="e.g. labbook">
        </div>
        <div class="form-group">
            <label class="form-label">Description</label>
            <input type="text" class="form-input" id="project-description" placeholder="e.g. Study tracker app">
        </div>
        <div class="form-group">
            <label class="form-label">GitHub URL (optional)</label>
            <input type="text" class="form-input" id="project-github-url" placeholder="https://github.com/...">
        </div>
        <div class="form-group">
            <label class="form-label">Start date (optional)</label>
            <input type="date" class="form-input" id="project-start-date">
        </div>
        <button class="btn btn-primary" id="add-project-btn">Add project</button>
    `;

    // Toggle handlers
    document.querySelectorAll('.toggle-project').forEach(toggle => {
        toggle.addEventListener('change', async () => {
            const id = toggle.dataset.id;
            const newStatus = toggle.checked ? 'active' : 'paused';
            await apiPatch(`/api/projects/${id}`, { status: newStatus });
        });
    });

    // Add project
    document.getElementById('add-project-btn').addEventListener('click', async () => {
        const name = document.getElementById('project-name').value;
        const description = document.getElementById('project-description').value;
        const githubUrl = document.getElementById('project-github-url').value;
        const startDate = document.getElementById('project-start-date').value;
        const alertDiv = document.getElementById('project-alert');

        if (!name) {
            alertDiv.innerHTML = '<div class="alert alert-error">Name is required.</div>';
            return;
        }
        if (!description) {
            alertDiv.innerHTML = '<div class="alert alert-error">Provide a description.</div>';
            return;
        }

        const result = await apiPost('/api/projects', {
            name,
            description,
            github_url: githubUrl || null,
            start_date: startDate || null,
        });

        if (result.ok) {
            renderProjects(container);
        } else {
            alertDiv.innerHTML = '<div class="alert alert-error">Failed to add project.</div>';
        }
    });
}
