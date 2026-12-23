// Router — handles page navigation
const routes = {
    'dashboard': renderDashboard,
    'log-session': renderLogSession,
    'certifications': renderCertifications,
    'completed': renderCompletedCerts,
    'projects': renderProjects,
};

function navigateTo(page) {
    const container = document.getElementById('main-content');

    // Update active nav link
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.toggle('active', link.dataset.page === page);
    });

    // Render the page
    const renderFn = routes[page];
    if (renderFn) {
        renderFn(container);
    }

    // Update URL hash
    window.location.hash = page;
}

// Nav click handlers
document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', (e) => {
        e.preventDefault();
        navigateTo(link.dataset.page);
    });
});

// Load initial page from hash or default to dashboard
const initialPage = window.location.hash.slice(1) || 'dashboard';
navigateTo(initialPage);
