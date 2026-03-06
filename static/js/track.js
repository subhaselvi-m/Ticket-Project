// ================= MAP =================
const map = L.map("map").setView([11.5, 78], 6);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "© OpenStreetMap"
}).addTo(map);

let marker = null;
let polyline = null;
let animation = null;

// ================= CLEAR =================
function clearMap() {
    if (marker) map.removeLayer(marker);
    if (polyline) map.removeLayer(polyline);
    if (animation) cancelAnimationFrame(animation);
}

// ================= SMOOTH MOVE =================
function animateMarker(route) {
    let i = 0;
    let progress = 0;

    function move() {
        if (i >= route.length - 1) return;

        const start = route[i];
        const end = route[i + 1];

        progress += 0.01;

        const lat = start[0] + (end[0] - start[0]) * progress;
        const lng = start[1] + (end[1] - start[1]) * progress;

        marker.setLatLng([lat, lng]);

        if (progress >= 1) {
            progress = 0;
            i++;
        }

        animation = requestAnimationFrame(move);
    }

    move();
}

// ================= BUS =================
function loadBus() {
    clearMap();

    const route = [
        [11.0168, 76.9558],   // Coimbatore
        [11.4, 77.4],
        [11.8, 78.0],
        [12.2, 78.6],
        [12.6, 79.3],
        [13.0827, 80.2707]   // Chennai
    ];

    polyline = L.polyline(route, {
        color: "blue",
        weight: 6
    }).addTo(map);

    map.fitBounds(polyline.getBounds());

    const busIcon = L.icon({
        iconUrl: "https://cdn-icons-png.flaticon.com/512/61/61231.png",
        iconSize: [40, 40],
        iconAnchor: [20, 20]
    });

    marker = L.marker(route[0], { icon: busIcon }).addTo(map);

    animateMarker(route);
}

// ================= AUTO START BUS =================
window.onload = () => {
    loadBus();
};
