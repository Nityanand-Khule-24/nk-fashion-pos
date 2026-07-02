document.addEventListener("DOMContentLoaded", function () {
    const ctx = document.getElementById('salesTrendsChart').getContext('2d');
    
    // Inject custom colors mapped to the CSS system variable configurations
    const primaryColor = '#1E3A8A'; 

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Daily Collection (₹)',
                data: [42000, 38000, 49000, 54280, 0, 0, 0], // Values drop to zero for upcoming days of week execution
                borderColor: primaryColor,
                backgroundColor: 'rgba(30, 58, 138, 0.04)',
                borderWidth: 3,
                tension: 0.35,
                fill: true,
                pointBackgroundColor: primaryColor,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false // Keeps chart clean and minimal
                }
            },
            scales: {
                x: {
                    grid: { display: false }
                },
                y: {
                    beginAtZero: true,
                    grid: { color: '#E2E8F0' }
                }
            }
        }
    });
});