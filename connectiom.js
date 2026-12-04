// Function to fetch data from MySQL via backend
async function fetchWasteData() {
    try {
        const response = await fetch('/data');
        if (!response.ok) {
            throw new Error('Failed to fetch data');
        }
        const data = await response.json();
        console.log('Connected to MySQL database successfully!');
        console.log('Fetched data:', data);
        return data;
    } catch (error) {
        console.error('Error connecting to database:', error);
        return null;
    }
}

// Function to query data by locality
async function queryByLocality(locality) {
    try {
        const response = await fetch(`/locality/${locality}`);
        if (!response.ok) {
            throw new Error('Failed to fetch locality data');
        }
        const data = await response.json();
        console.log(`Data for locality ${locality}:`, data);
        return data;
    } catch (error) {
        console.error('Error querying locality:', error);
        return null;
    }
}

// Example usage (you can call these functions from other scripts)
// fetchWasteData();
// queryByLocality('Sun City, Pune');