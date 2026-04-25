// AI Skill Analyzer - Main JavaScript

// Utility function for fade-in animation
document.addEventListener('DOMContentLoaded', function() {
    // Add fade-in class to dynamically created elements
    const observer = new MutationObserver(function(mutations) {
        mutations.forEach(function(mutation) {
            if (mutation.addedNodes.length) {
                mutation.addedNodes.forEach(function(node) {
                    if (node.nodeType === 1) { // Element node
                        node.classList.add('fade-in');
                    }
                });
            }
        });
    });

    const resultsContainer = document.getElementById('resultsContainer');
    if (resultsContainer) {
        observer.observe(resultsContainer, { childList: true, subtree: true });
    }
});

// Smoothly scroll to results
function scrollToResults() {
    const resultsContainer = document.getElementById('resultsContainer');
    if (resultsContainer && resultsContainer.style.display !== 'none') {
        setTimeout(() => {
            resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
    }
}
