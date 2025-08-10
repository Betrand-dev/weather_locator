document.addEventListener('DOMContentLoaded', () => {
    getAndSendLocation();
});

async function getAndSendLocation() {
    try {
        //try broswer geolocation first
        const position = await getBroswerLocation();
        await sendLocationToBackend({
            lat: position.coords.latitude,
            lon: position.coords.longitude,
            method: 'geolocation'
        });
    } catch (geolocationError) {
        console.log('geolocation failed, trying Ip based location');
        try {
            //fallback to ip based location
            const ipLocation = await getIPLocation();
            await sendLocationToBackend({
                city: ipLocation.city,
                region: ipLocation.region,
                country: ipLocation.country,
                method: 'ip'
            });
        } catch (ipError) {
            console.log('Both location methods failed');
            //redirect to default
            window.location = '/default_location';
        }
    }
}

function getBroswerLocation() {
    return new Promise((resolve, reject) => {
        if (!navigator.geolocation) {
            reject('geolocation not supported');
            return;
        }
        navigator.geolocation.getCurrentPosition(resolve, reject);
    });
}

async function getIPLocation() {
    const response = await fetch('https://ipapi.co/json/');
    if (!response.ok) throw new Error('ip location failed');
    return await response.json();
}

async function sendLocationToBackend(locationData) {
    const response = await fetch('/get-location', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(locationData)
    });

    if (!response.ok) {
        throw new Error('failed to send location to backend');
    }
    // the backend will handle the redirect to the weather page
    window.location.href = '/weather'
}