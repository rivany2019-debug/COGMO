from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import timedelta

from .models import Station, Reading


def error_response(code: str, message: str, status_code: int = 400):
    return Response(
        {
            "error": {
                "code": code,
                "message": message,
            }
        },
        status=status_code,
    )


@api_view(["GET"])
def health(request):
    return Response({"status": "ok", "database": "ok"})


@api_view(["GET"])
def list_stations(request):
    stations = Station.objects.all()  # já vem ordenado pelo Meta

    result = []
    for station in stations:
        # Pega a leitura mais recente de qualquer métrica
        latest = (
            Reading.objects.filter(station=station)
            .order_by("-timestamp")
            .first()
        )
        updated_at = latest.timestamp.strftime("%Y-%m-%dT%H:%M:%SZ") if latest else None

        result.append({
            "id": station.id,
            "name": station.name,
            "river": station.river,
            "municipality": station.municipality,
            "updated_at": updated_at,
        })

    return Response({
        "data_mode": "simulation",
        "stations": result,
    })


@api_view(["GET"])
def station_summary(request, station_id: str):
    try:
        station = Station.objects.get(id=station_id)
    except Station.DoesNotExist:
        return error_response("station_not_found", "Estação não encontrada.", status.HTTP_404_NOT_FOUND)

    latest_level = (
        Reading.objects.filter(station=station, metric="level")
        .order_by("-timestamp")
        .first()
    )
    latest_rain = (
        Reading.objects.filter(station=station, metric="rain")
        .order_by("-timestamp")
        .first()
    )

    return Response({
        "data_mode": "simulation",
        "message": "Amostra simulada. Não representa condições reais.",
        "station": {
            "id": station.id,
            "name": station.name,
            "river": station.river,
            "municipality": station.municipality,
        },
        "latest": {
            "level_observed_at": latest_level.timestamp.strftime("%Y-%m-%dT%H:%M:%SZ") if latest_level else None,
            "level_m": latest_level.value if latest_level else None,
            "rain_observed_at": latest_rain.timestamp.strftime("%Y-%m-%dT%H:%M:%SZ") if latest_rain else None,
            "rain_mm_h": latest_rain.value if latest_rain else None,
        },
    })


@api_view(["GET"])
def station_series(request, station_id: str):
    try:
        station = Station.objects.get(id=station_id)
    except Station.DoesNotExist:
        return error_response("station_not_found", "Estação não encontrada.", status.HTTP_404_NOT_FOUND)

    metric = request.query_params.get("metric", "level").lower()
    if metric not in ("level", "rain"):
        return error_response("invalid_metric", "Métrica inválida. Use \"level\" ou \"rain\".")

    try:
        hours = int(request.query_params.get("hours", 24))
    except (TypeError, ValueError):
        return error_response("invalid_hours", "O parâmetro hours deve ser um inteiro entre 1 e 72.")

    if hours < 1 or hours > 72:
        return error_response("invalid_hours", "O parâmetro hours deve ser um inteiro entre 1 e 72.")

    now = timezone.now().replace(minute=0, second=0, microsecond=0)
    to = now
    from_ = now - timedelta(hours=hours)

    readings = (
        Reading.objects.filter(
            station=station,
            metric=metric,
            timestamp__gte=from_,
            timestamp__lte=to,
        )
        .order_by("timestamp")
    )

    points = [
        {
            "timestamp": r.timestamp.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "value": r.value,
        }
        for r in readings
    ]

    return Response({
        "data_mode": "simulation",
        "station_id": station_id,
        "metric": metric,
        "unit": "m" if metric == "level" else "mm/h",
        "interval_minutes": 60,
        "from": from_.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "to": to.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "points": points,
    })