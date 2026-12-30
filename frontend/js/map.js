// Interactive Leaflet Map Controller for TripPilot AI

let mapInstance = null;
let layerGroup = null;

const DAY_COLORS = ["#0d7a5f", "#1d4ed8", "#7c3aed", "#c2410c", "#0f766e", "#be123c"];

export function destroyMap() {
  if (mapInstance) {
    mapInstance.remove();
    mapInstance = null;
    layerGroup = null;
  }
}

export function renderTripMap(containerId, dayPlans, selectedDayNumber) {
  const el = document.getElementById(containerId);
  if (!el) return;

  if (typeof window.L === "undefined") {
    el.innerHTML = `<div style="height:100%;display:grid;place-items:center;padding:24px;text-align:center;color:#475569;">
      <div>
        <strong>Interactive Map Unavailable Offline</strong>
        <p style="font-size:0.85rem;margin:6px 0 0;">Connect to the internet to load map tiles. Your route order and distances are still fully calculated.</p>
      </div>
    </div>`;
    return;
  }

  if (mapInstance) {
    mapInstance.remove();
    mapInstance = null;
  }

  const daysToShow = selectedDayNumber
    ? dayPlans.filter((d) => d.day_number === selectedDayNumber)
    : dayPlans;

  mapInstance = window.L.map(el, { zoomControl: true, scrollWheelZoom: false });
  window.L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19,
  }).addTo(mapInstance);

  layerGroup = window.L.featureGroup().addTo(mapInstance);
  const allCoords = [];

  daysToShow.forEach((day, dIdx) => {
    const color = DAY_COLORS[(day.day_number - 1) % DAY_COLORS.length];
    const coords = [];
    let stopNum = 1;

    day.stops.forEach((stop) => {
      if (stop.kind !== "attraction" || !stop.attraction) return;
      const { lat, lon, name, category, price_eur, description } = stop.attraction;
      const pt = [lat, lon];
      coords.push(pt);
      allCoords.push(pt);

      const icon = window.L.divIcon({
        className: "",
        html: `<div class="tp-marker" style="background:${color}">${selectedDayNumber ? stopNum : day.day_number}</div>`,
        iconSize: [28, 28],
        iconAnchor: [14, 14],
      });

      const marker = window.L.marker(pt, { icon }).addTo(layerGroup);
      marker.bindPopup(
        `<div style="min-width:190px;font-family:Inter,sans-serif;">
          <div style="font-size:11px;font-weight:700;color:${color};text-transform:uppercase;">Day ${day.day_number} · ${stop.start_time}–${stop.end_time}</div>
          <div style="font-size:14px;font-weight:700;margin:3px 0;">${name}</div>
          <div style="font-size:12px;color:#475569;margin-bottom:4px;">${category} · ${price_eur > 0 ? "€" + price_eur : "Free"} · Crowd: ${stop.crowd_label}</div>
          <div style="font-size:11.5px;color:#64748b;">${description}</div>
        </div>`
      );
      stopNum += 1;
    });

    if (coords.length >= 2) {
      window.L.polyline(coords, {
        color,
        weight: 4,
        opacity: 0.85,
        dashArray: dIdx > 0 && !selectedDayNumber ? "6 6" : null,
      }).addTo(layerGroup);
    }
  });

  if (allCoords.length >= 2) {
    window.L.polyline(allCoords, {
      color: "#0d7a5f",
      weight: 3.5,
      opacity: 0.85,
    }).addTo(layerGroup);
  }

  if (allCoords.length > 0) {
    const bounds = window.L.latLngBounds(allCoords);
    mapInstance.fitBounds(bounds, { padding: [36, 36], maxZoom: 14 });
  } else {
    mapInstance.setView([48.8566, 2.3522], 12);
  }

  setTimeout(() => {
    if (mapInstance) mapInstance.invalidateSize();
  }, 120);
}
