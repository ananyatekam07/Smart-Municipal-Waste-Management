function createChart(canvasId, chartType, labels, data, options = {}) {
    const canvasElement = document.getElementById(canvasId);
    if (!canvasElement) {
        console.error('Canvas element not found:', canvasId);
        return;
    }
    
    try {
        const ctx = canvasElement.getContext('2d');
        new Chart(ctx, {
            type: chartType,
            data: {
                labels: labels,
                datasets: [{
                    label: options.label || 'Value',
                    data: data,
                    backgroundColor: options.backgroundColor || [
                        '#4e73df', '#1cc88a', '#36b9cc', '#f6c23e', '#e74a3b', '#858796', '#5a5c69', '#3a5a7e'
                    ],
                    borderColor: '#ffffff',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: { display: true, position: 'top' },
                    title: { display: false }
                },
                scales: chartType === 'pie' || chartType === 'doughnut' ? {} : {
                    y: { beginAtZero: true }
                }
            }
        });
        console.log('Chart created:', canvasId);
    } catch (error) {
        console.error('Error creating chart:', canvasId, error);
    }
}

function loadAnalyticsCharts() {
    console.log('Loading analytics charts...');
    
    fetch('/analytics/locality')
        .then(response => response.json())
        .then(data => {
            console.log('Locality data:', data);
            createChart('dailyChart', 'bar', data.labels, data.data, { label: 'Total Waste by Locality (kg)' });
        })
        .catch(error => console.error('Error fetching locality chart:', error));

    fetch('/analytics/building_type')
        .then(response => response.json())
        .then(data => {
            console.log('Building type data:', data);
            createChart('typeChart', 'pie', data.labels, data.data, { label: 'Buildings by Type' });
        })
        .catch(error => console.error('Error fetching building type chart:', error));

    fetch('/analytics/frequency')
        .then(response => response.json())
        .then(data => {
            console.log('Frequency data:', data);
            createChart('monthlyChart', 'doughnut', data.labels, data.data, { label: 'Collection Frequency' });
        })
        .catch(error => console.error('Error fetching frequency chart:', error));

    fetch('/analytics/waste_composition')
        .then(response => response.json())
        .then(data => {
            console.log('Waste composition data:', data);
            createChart('truckChart', 'doughnut', data.labels, data.data, { label: 'Waste Composition (kg)' });
        })
        .catch(error => console.error('Error fetching waste composition chart:', error));
}

function loadAnalyticsTable() {
    console.log('Loading analytics table...');
    fetch('/analytics/recent')
        .then(response => response.json())
        .then(records => {
            console.log('Received records:', records);
            const tableContainer = document.getElementById('analytics-table');
            if (!tableContainer) {
                console.error('Table container not found');
                return;
            }
            if (!records || records.length === 0) {
                tableContainer.innerHTML = '<p>No analytics records available.</p>';
                return;
            }

            const headers = Object.keys(records[0]);
            let html = '<table class="analytics-table"><thead><tr>';
            headers.forEach(header => {
                html += `<th>${header.replace(/_/g, ' ').toUpperCase()}</th>`;
            });
            html += '</tr></thead><tbody>';

            records.forEach(record => {
                html += '<tr>';
                headers.forEach(header => {
                    let value = record[header];
                    if (value === null || value === undefined) value = '-';
                    html += `<td>${value}</td>`;
                });
                html += '</tr>';
            });

            html += '</tbody></table>';
            tableContainer.innerHTML = html;
            console.log('Table rendered with', records.length, 'records');
        })
        .catch(error => {
            console.error('Error fetching analytics table:', error);
            const tableContainer = document.getElementById('analytics-table');
            if (tableContainer) tableContainer.innerHTML = '<p>Error loading analytics table.</p>';
        });
}

document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, starting analytics...');
    loadAnalyticsCharts();
    loadAnalyticsTable();
});
