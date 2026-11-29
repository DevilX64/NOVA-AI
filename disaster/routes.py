import requests
from flask import jsonify, request
from disaster import disaster_bp

GDACS_API = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH"


@disaster_bp.route("/api/disasters", methods=["GET"])
def get_disasters():

    try:
        response = requests.get(
            GDACS_API,
            params={"limit": 20},
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        events = data.get("features", [])

        disasters = []

        for event in events:
            properties = event.get("properties", {})
            geometry = event.get("geometry", {})

            disasters.append({
                "title": properties.get("name", "Unknown event"),
                "type": properties.get("eventtype", "Unknown"),
                "country": properties.get("country", "Unknown"),
                "alert_level": properties.get("alertlevel", "Unknown"),
                "date": properties.get("fromdate", "Unknown"),
                "coordinates": geometry.get("coordinates", [])
            })

        return jsonify({
            "status": "success",
            "total_events": len(disasters),
            "events": disasters
        })

    except requests.RequestException as e:
        print("GDACS CONNECTION ERROR:",str(e))

        return jsonify({
            "status": "error",
            "message": "GDACS connection failed.",
            "details": str(e)
            }),503
    
    except (ValueError, TypeError):
        return jsonify({
            "status": "error",
            "message": "The disaster data provider returned an unexpected response."
        }), 502

@disaster_bp.route("/api/risk-analysis", methods=["GET"])
def analyse_risk():

    location = request.args.get("location", "").strip()

    if not location:
        return jsonify({
            "status": "error",
            "message": "Please provide a location."
        }), 400

    try:
        # Find the location coordinates
        geo_response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={
                "name": location,
                "count": 1,
                "language": "en",
                "format": "json"
            },
            timeout=60
        )

        geo_response.raise_for_status()
        geo_data = geo_response.json()

        places = geo_data.get("results", [])

        if not places:
            return jsonify({
                "status": "error",
                "message": "Location not found."
            }), 404

        place = places[0]

        latitude = place["latitude"]
        longitude = place["longitude"]

        # Retrieve weather forecast
        weather_response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,wind_speed_10m,precipitation",
                "daily": "precipitation_probability_max,precipitation_sum,wind_speed_10m_max",
                "forecast_days": 1,
                "timezone": "auto"
            },
            timeout=15
        )

        weather_response.raise_for_status()
        weather = weather_response.json()

        current = weather.get("current", {})
        daily = weather.get("daily", {})

        rainfall = daily.get("precipitation_sum", [0])[0] or 0
        rain_probability = daily.get(
            "precipitation_probability_max", [0]
        )[0] or 0

        wind = daily.get("wind_speed_10m_max", [0])[0] or 0

        # Basic weather-risk screening
        if rain_probability >= 70 or rainfall >= 50 or wind >= 60:
            risk_level = "ELEVATED"

        elif rain_probability >= 40 or rainfall >= 20 or wind >= 40:
            risk_level = "MODERATE"

        else:
            risk_level = "LOW"

        explanation = (
            f"Forecast rainfall: {rainfall} mm. "
            f"Maximum rainfall probability: {rain_probability}%. "
            f"Maximum forecast wind speed: {wind} km/h. "
            "This is a basic weather-based screening estimate, "
            "not an official disaster warning."
        )

        return jsonify({
            "status": "success",
            "location": place.get("name", location),
            "country": place.get("country", "Unknown"),
            "risk_level": risk_level,
            "explanation": explanation,
            "weather": current,
            "coordinates": {
                "latitude": latitude,
                "longitude": longitude
            }
        })

    except requests.RequestException as e:

        print("WEATHER API ERROR:", str(e))

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve weather information."
        }), 503