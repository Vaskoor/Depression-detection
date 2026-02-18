import math
import logging
import requests

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.conf import settings

from .models import Clinic

logger = logging.getLogger(__name__)


def _haversine(lat1, lon1, lat2, lon2) -> float:
    """Return distance in km between two lat/lng points."""
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


@login_required
def clinic_map(request):
    """Render the clinic finder map page."""
    return render(request, 'clinics/map.html')


@login_required
def nearby_clinics_api(request):
    """
    Return nearby psychiatrist clinics as JSON.
    Priority: Google Maps Places API → local DB → OpenStreetMap Nominatim
    """
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')

    if not lat or not lng:
        return JsonResponse({'error': 'lat and lng are required.'}, status=400)

    try:
        lat, lng = float(lat), float(lng)
    except ValueError:
        return JsonResponse({'error': 'Invalid coordinates.'}, status=400)

    # ── Option 1: Google Maps ─────────────────────────────────────────────────
    api_key = settings.GOOGLE_MAPS_API_KEY
    if api_key:
        try:
            url = (
                "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
                f"?location={lat},{lng}&radius=15000"
                "&type=doctor&keyword=psychiatrist+mental+health"
                f"&key={api_key}"
            )
            resp = requests.get(url, timeout=5).json()
            clinics = []
            for place in resp.get('results', [])[:12]:
                loc = place['geometry']['location']
                clinics.append({
                    'name':     place['name'],
                    'address':  place.get('vicinity', ''),
                    'lat':      loc['lat'],
                    'lng':      loc['lng'],
                    'rating':   place.get('rating', None),
                    'open_now': place.get('opening_hours', {}).get('open_now', None),
                    'distance': round(_haversine(lat, lng, loc['lat'], loc['lng']), 2),
                    'source':   'google',
                })
            return JsonResponse({'clinics': sorted(clinics, key=lambda c: c['distance'])})
        except Exception:
            logger.warning("Google Maps API failed — falling back to DB.")

    # ── Option 2: Local DB ────────────────────────────────────────────────────
    db_clinics = Clinic.objects.filter(is_active=True)
    nearby = []
    for clinic in db_clinics:
        dist = _haversine(lat, lng, clinic.latitude, clinic.longitude)
        if dist <= 50:  # within 50 km
            nearby.append({
                'name':     clinic.name,
                'address':  clinic.address,
                'lat':      clinic.latitude,
                'lng':      clinic.longitude,
                'rating':   clinic.rating,
                'phone':    clinic.phone,
                'distance': round(dist, 2),
                'source':   'database',
            })

    if nearby:
        return JsonResponse({'clinics': sorted(nearby, key=lambda c: c['distance'])[:10]})

    # ── Option 3: OpenStreetMap Nominatim ─────────────────────────────────────
    try:
        osm_url = (
            "https://nominatim.openstreetmap.org/search"
            f"?q=psychiatrist&lat={lat}&lon={lng}"
            "&format=json&limit=10&bounded=1"
            f"&viewbox={lng-0.3},{lat+0.3},{lng+0.3},{lat-0.3}"
        )
        headers = {'User-Agent': 'MindScanApp/1.0'}
        osm_resp = requests.get(osm_url, headers=headers, timeout=5).json()
        clinics = []
        for place in osm_resp:
            clat = float(place['lat'])
            clng = float(place['lon'])
            clinics.append({
                'name':     place.get('display_name', 'Mental Health Clinic').split(',')[0],
                'address':  place.get('display_name', ''),
                'lat':      clat,
                'lng':      clng,
                'distance': round(_haversine(lat, lng, clat, clng), 2),
                'source':   'osm',
            })
        return JsonResponse({'clinics': sorted(clinics, key=lambda c: c['distance'])})
    except Exception:
        logger.exception("OpenStreetMap fallback failed")

    return JsonResponse({'clinics': [], 'message': 'No clinics found near your location.'})
