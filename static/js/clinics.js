/**
 * MindScan — Clinic Finder Map Module
 */

(function () {
  'use strict';

  let map     = null;
  let markers = [];

  // ── Init Map ───────────────────────────────────────────────────────────────
  window.initMap = function () {
    const defaultPos = { lat: 40.7128, lng: -74.0060 };  // NYC fallback

    map = new google.maps.Map(document.getElementById('map'), {
      zoom:             13,
      center:           defaultPos,
      mapTypeControl:   false,
      fullscreenControl: false,
      styles: [
        { featureType: 'poi.business', stylers: [{ visibility: 'off' }] },
      ],
    });

    getUserLocation();
  };

  function getUserLocation() {
    if (!navigator.geolocation) {
      fetchClinics(40.7128, -74.0060);
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const { latitude: lat, longitude: lng } = pos.coords;
        map.setCenter({ lat, lng });

        // Blue dot for user location
        new google.maps.Marker({
          position:  { lat, lng },
          map,
          title:     'Your Location',
          icon:      { path: google.maps.SymbolPath.CIRCLE, scale: 8, fillColor: '#3B6FE0', fillOpacity: 1, strokeColor: '#fff', strokeWeight: 2 },
        });

        fetchClinics(lat, lng);
      },
      () => fetchClinics(40.7128, -74.0060)
    );
  }

  // ── API Call ───────────────────────────────────────────────────────────────
  async function fetchClinics(lat, lng) {
    const listEl    = document.getElementById('clinic-list');
    const loadingEl = document.getElementById('clinic-loading');

    if (loadingEl) loadingEl.style.display = 'block';
    if (listEl)    listEl.innerHTML = '';

    try {
      const resp = await fetch(`/api/clinics/nearby/?lat=${lat}&lng=${lng}`);
      const data = await resp.json();

      if (loadingEl) loadingEl.style.display = 'none';

      if (!data.clinics || data.clinics.length === 0) {
        if (listEl) listEl.innerHTML = '<p style="color:#6B7280;padding:1rem;">No clinics found nearby.</p>';
        return;
      }

      clearMarkers();
      const bounds = new google.maps.LatLngBounds();

      data.clinics.forEach((clinic, i) => {
        const marker = new google.maps.Marker({
          position: { lat: clinic.lat, lng: clinic.lng },
          map,
          title:    clinic.name,
          label:    { text: String(i + 1), color: '#fff', fontWeight: 'bold' },
          icon: {
            path:       google.maps.SymbolPath.MAP_PIN,
            scale:      12,
            fillColor:  '#3B6FE0',
            fillOpacity: 1,
            strokeColor: '#fff',
            strokeWeight: 2,
          },
        });

        const infoWindow = new google.maps.InfoWindow({
          content: `
            <div style="font-family:sans-serif;max-width:220px;">
              <strong>${clinic.name}</strong><br>
              <small style="color:#6B7280;">${clinic.address}</small><br>
              ${clinic.rating ? `<span style="color:#F59E0B;">★ ${clinic.rating}</span>&nbsp;` : ''}
              ${clinic.distance ? `<span style="color:#3B6FE0;">${clinic.distance} km away</span>` : ''}
            </div>
          `,
        });

        marker.addListener('click', () => infoWindow.open(map, marker));
        markers.push(marker);
        bounds.extend({ lat: clinic.lat, lng: clinic.lng });

        // List item
        if (listEl) {
          const item = document.createElement('div');
          item.className = 'clinic-item';
          item.innerHTML = `
            <div>
              <h4>${i + 1}. ${clinic.name}</h4>
              <p>${clinic.address}</p>
              ${clinic.phone ? `<p>📞 ${clinic.phone}</p>` : ''}
            </div>
            <div style="text-align:right">
              ${clinic.rating ? `<div class="badge badge-warning" style="margin-bottom:4px;">★ ${clinic.rating}</div>` : ''}
              <div class="clinic-dist">${clinic.distance} km</div>
            </div>
          `;
          item.addEventListener('click', () => {
            map.panTo({ lat: clinic.lat, lng: clinic.lng });
            map.setZoom(15);
            google.maps.event.trigger(marker, 'click');
          });
          listEl.appendChild(item);
        }
      });

      map.fitBounds(bounds);

    } catch (err) {
      if (loadingEl) loadingEl.style.display = 'none';
      console.error('Clinic fetch error:', err);
    }
  }

  function clearMarkers() {
    markers.forEach(m => m.setMap(null));
    markers = [];
  }

})();
