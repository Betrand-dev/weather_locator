// automatically fetches the location of the user

//window.onload = function () {
//    if (navigator.geolocation) {
//        navigator.geolocation.getCurrentPosition(function (position) {
//            const latitude = position.coords.latitude;
//            const longitude = position.coords.longitude;
//
//            // send to python backend silently
//            fetch('/get-location', {
//                method: 'POST',
//                headers: {
//                    'Content-Type': 'application/json'
//                },
//                body: JSON.stringify({ lat: latitude, lon: longitude }),
//            }).then(() => window.location.reload());
//        }, (error) => {
//            console.error('Location access denied Falling back to ip', error);
//            fetch('/get-location-ip').then(() => window.location.reload());
//        }
//        );
//    } else {
//        console.error('Geolocation is not supported by this browser. Falling back to IP location.');
//        fetch('/get-location-ip').then(() => window.location.reload());
//    }
//};

document.addEventListener('DOMContentLoaded', () => {
    const themeToggle = document.getElementById('theme-toggle');
    const htmlElement = document.documentElement;

    // Check for saved user preference or use system preference
    const savedTheme = localStorage.getItem('theme');
    const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;

    // Set initial theme
    if (savedTheme) {
        htmlElement.setAttribute('data-theme', savedTheme);
    } else {
        htmlElement.setAttribute('data-theme', systemPrefersDark ? 'dark' : 'light');
    }

    // Toggle theme on button click
    themeToggle.addEventListener('click', () => {
        const currentTheme = htmlElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

        htmlElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);

        // Dispatch event for other parts of the app if needed
        document.dispatchEvent(new CustomEvent('themeChanged', { detail: newTheme }));
    });

    // Watch for system theme changes (if no user preference set)
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
        if (!localStorage.getItem('theme')) {
            htmlElement.setAttribute('data-theme', e.matches ? 'dark' : 'light');
        }
    });
});