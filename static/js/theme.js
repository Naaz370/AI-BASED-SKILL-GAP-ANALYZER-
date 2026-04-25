(function() {
    const savedTheme = localStorage.getItem('skillbridge-theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    console.log('[Theme] Loaded on page start:', savedTheme);
})();

// DOM-ready: Setup theme toggle button
document.addEventListener('DOMContentLoaded', function() {
    const toggle = document.getElementById('theme-toggle');
    if (!toggle) return;
    
    const icon = toggle.querySelector('.theme-icon');
    
    // Light & Dark mode variable sets
    const lightVars = {
        '--primary-bg': '#FFFFFF',
        '--secondary-bg': '#F4F7FA',
        '--tertiary-bg': '#EDF1F7',
        '--card-bg': '#FFFFFF',
        '--text-primary': '#1A1A2E',
        '--text-secondary': '#5A6A85',
        '--text-tertiary': '#8492A6',
        '--border': '#E4E9F0',
        '--nav-bg': '#FFFFFF',
        '--shadow': '0 4px 24px rgba(0, 0, 0, 0.06)',
        '--shadow-lg': '0 8px 40px rgba(0, 0, 0, 0.08)',
        '--primary-accent': '#0066FF',
        '--accent-light': '#E8F0FE',
        '--hero-bg': 'linear-gradient(135deg, #FFFFFF 0%, #F0F5FF 100%)'
    };
    
    const darkVars = {
        '--primary-bg': '#0F1419',
        '--secondary-bg': '#1A2332',
        '--tertiary-bg': '#1E2A3A',
        '--card-bg': '#1A2332',
        '--text-primary': '#FFFFFF',
        '--text-secondary': '#B8C5D6',
        '--text-tertiary': '#8A9AB0',
        '--border': '#2A3A4E',
        '--nav-bg': '#0F1419',
        '--shadow': '0 4px 24px rgba(0, 0, 0, 0.3)',
        '--shadow-lg': '0 8px 40px rgba(0, 0, 0, 0.4)',
        '--primary-accent': '#4A9FFF',
        '--accent-light': '#1e3a5f',
        '--hero-bg': 'linear-gradient(135deg, #0F1419 0%, #1A2A3A 100%)'
    };
    
    function applyThemeVars(vars) {
        for (const [key, value] of Object.entries(vars)) {
            document.documentElement.style.setProperty(key, value);
        }
    }
    
    // Initialize toggle icon
    function updateIcon(theme) {
        if (icon) {
            icon.textContent = theme === 'dark' ? '☀️' : '🌙';
        }
    }
    
    const currentTheme = document.documentElement.getAttribute('data-theme');
    updateIcon(currentTheme);
    
    // Toggle theme on click
    toggle.addEventListener('click', function() {
        const oldTheme = document.documentElement.getAttribute('data-theme');
        const newTheme = oldTheme === 'dark' ? 'light' : 'dark';
        
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('skillbridge-theme', newTheme);
        applyThemeVars(newTheme === 'dark' ? darkVars : lightVars);
        updateIcon(newTheme);
        
        // Update body background for dark mode
        document.body.style.background = newTheme === 'dark' 
            ? 'var(--secondary-bg)' 
            : 'var(--secondary-bg)';
        
        console.log('[Theme] Switched to:', newTheme);
        
        // Notify external chart libraries to update colors
        if (typeof window.updateChartsTheme === 'function') {
            window.updateChartsTheme(newTheme);
        }
    });
});
