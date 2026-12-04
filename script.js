
/* Counter */
fetch('/stats')
.then(response => response.json())
.then(data => {
    let count = 0;
    let target = data.total_waste;
    let counter = document.getElementById("wasteCounter");

    if (counter) {
        let interval = setInterval(() => {
            count += Math.ceil(target / 30);
            counter.innerText = count + " kg";
            if (count >= target) {
                clearInterval(interval);
                counter.innerText = target + " kg";
            }
        }, 30);
    }

    const activeTrucks = document.querySelector('.card:nth-child(2) p');
    const areasCovered = document.querySelector('.card:nth-child(3) p');
    const pendingPickups = document.querySelector('.card:nth-child(4) p');
    if (activeTrucks) activeTrucks.innerText = data.active_trucks;
    if (areasCovered) areasCovered.innerText = data.areas_covered;
    if (pendingPickups) pendingPickups.innerText = data.pending_pickups;

    const connectionStatus = document.getElementById('connection-status');
    if (connectionStatus) {
        connectionStatus.innerText = '✅ Connected to MySQL Database';
        connectionStatus.style.color = 'green';
    }
})
.catch(error => {
    console.error('Error fetching stats:', error);
    const connectionStatus = document.getElementById('connection-status');
    if (connectionStatus) {
        connectionStatus.innerText = '❌ Database Connection Failed';
        connectionStatus.style.color = 'red';
    }
});

/* Map */
if(document.getElementById("map")){
var map = L.map('map').setView([18.5204,73.8567],12)

L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map)

L.marker([18.5204,73.8567]).addTo(map).bindPopup("Truck 04")
L.marker([18.4529, 73.8580]).addTo(map).bindPopup("Truck - Katraj");
L.marker([18.4695, 73.8896]).addTo(map).bindPopup("Truck - Kondhwa");
L.marker([18.5425, 73.7937]).addTo(map).bindPopup("Truck - Pashan");
}

// Function to query by locality
function queryLocality() {
    const locality = document.getElementById('locality-input').value.trim();
    if (!locality) {
        alert('Please enter a locality');
        return;
    }

    const url = `${window.location.origin}/locality/${encodeURIComponent(locality)}`;
    console.log('Query URL:', url);
    fetch(url)
    .then(response => {
        if (!response.ok) {
            throw new Error('Request failed: ' + response.status + ' ' + response.statusText);
        }
        return response.json();
    })
    .then(data => {
        const resultsDiv = document.getElementById('query-results');
        if (data.length === 0) {
            resultsDiv.innerHTML = '<p>No data found for this locality.</p>';
        } else {
            let html = '<h4>Results for ' + locality + ':</h4><ul>';
            data.forEach(item => {
                const dry = Number(item.dry_waste_kg_per_building) || 0;
                const wet = Number(item.wet_waste_kg_per_building) || 0;
                html += `<li>${item.building_name}: ${dry + wet} kg total waste</li>`;
            });
            html += '</ul>';
            resultsDiv.innerHTML = html;
        }
    })
    .catch(error => {
        console.error('Error querying locality:', error);
        document.getElementById('query-results').innerHTML = `<p>Error fetching data: ${error.message}</p>`;
    });
}
