def generate_alerts(weather):
    alerts = []

    location = weather.get("location", "Selected Location")

    temperature = weather.get("temperature")
    rain_probability = weather.get("rain_probability")
    wind_speed = weather.get("wind_speed")
    weather_code = weather.get("weather_code")

    # Temperature alerts
    if temperature is not None:

        if temperature >= 45:
            alerts.append({
                "alert_type": "Extreme Heat",
                "severity": "EXTREME",
                "location": location,
                "description": f"Temperature is around {temperature}°C.",
                "recommendation": (
                    "Avoid unnecessary outdoor exposure, "
                    "stay hydrated, and seek a cool environment."
                )
            })

        elif temperature >= 40:
            alerts.append({
                "alert_type": "Heatwave",
                "severity": "HIGH",
                "location": location,
                "description": f"Temperature is around {temperature}°C.",
                "recommendation": (
                    "Stay hydrated and avoid prolonged exposure "
                    "to direct sunlight."
                )
            })

        elif temperature >= 37:
            alerts.append({
                "alert_type": "High Temperature",
                "severity": "MODERATE",
                "location": location,
                "description": f"Temperature is around {temperature}°C.",
                "recommendation": (
                    "Limit strenuous outdoor activities during "
                    "the hottest part of the day."
                )
            })

    # Rain alerts
    if rain_probability is not None:

        if rain_probability >= 90:
            alerts.append({
                "alert_type": "Heavy Rain Advisory",
                "severity": "HIGH",
                "location": location,
                "description": f"Rain probability is {rain_probability}%.",
                "recommendation": (
                    "Carry rain protection and avoid unnecessary "
                    "travel through waterlogged areas."
                )
            })

        elif rain_probability >= 80:
            alerts.append({
                "alert_type": "Rain Advisory",
                "severity": "MODERATE",
                "location": location,
                "description": f"Rain probability is {rain_probability}%.",
                "recommendation": (
                    "Plan outdoor activities carefully "
                    "and carry rain protection."
                )
            })

    # Wind alerts
    if wind_speed is not None:

        if wind_speed >= 50:
            alerts.append({
                "alert_type": "Strong Wind Warning",
                "severity": "EXTREME",
                "location": location,
                "description": f"Wind speed is around {wind_speed} km/h.",
                "recommendation": (
                    "Avoid exposed areas and secure loose "
                    "outdoor objects."
                )
            })

        elif wind_speed >= 35:
            alerts.append({
                "alert_type": "Strong Wind Advisory",
                "severity": "HIGH",
                "location": location,
                "description": f"Wind speed is around {wind_speed} km/h.",
                "recommendation": (
                    "Use caution outdoors and secure "
                    "loose objects."
                )
            })

    # Thunderstorm alerts
    if weather_code in [95, 96, 99]:
        alerts.append({
            "alert_type": "Thunderstorm Advisory",
            "severity": "HIGH",
            "location": location,
            "description": (
                "Thunderstorm conditions are indicated "
                "by the weather data."
            ),
            "recommendation": (
                "Move indoors and avoid exposed areas "
                "during lightning activity."
            )
        })

    return alerts