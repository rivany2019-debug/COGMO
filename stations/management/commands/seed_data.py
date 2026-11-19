from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import math
import random

from stations.models import Station, Reading


class Command(BaseCommand):
    help = "Popula o banco com estações e leituras simuladas"

    def handle(self, *args, **options):
        # Limpa dados antigos
        Reading.objects.all().delete()
        Station.objects.all().delete()

        stations_data = [
            {
                "id": "EST-01",
                "name": "Estação Aurora",
                "river": "Rio Aurora",
                "municipality": "Vila Aurora",
            },
            {
                "id": "EST-02",
                "name": "Estação Horizonte",
                "river": "Rio Horizonte",
                "municipality": "Cidade Horizonte",
            },
            {
                "id": "EST-03",
                "name": "Estação Vale Verde",
                "river": "Rio Vale Verde",
                "municipality": "Vale Verde",
            },
        ]

        stations = []
        for data in stations_data:
            station = Station.objects.create(**data)
            stations.append(station)
            self.stdout.write(f"Estação criada: {station.name}")

        now = timezone.now().replace(minute=0, second=0, microsecond=0)

        for station in stations:
            base_level = 1.25
            base_rain = 0.4

            if station.id == "EST-02":
                base_level += 0.35
                base_rain += 0.2
            if station.id == "EST-03":
                base_level += 0.18
                base_rain += 0.1

            for i in range(80, -1, -1):
                ts = now - timedelta(hours=i)

                # Lacunas intencionais (não interpolar)
                if i in {12, 37, 55}:
                    continue

                # Level
                level_value = round(
                    base_level + math.sin(i / 6) * 0.22 + (random.random() - 0.5) * 0.07, 2
                )
                Reading.objects.create(
                    station=station,
                    metric="level",
                    timestamp=ts,
                    value=level_value,
                )

                # Rain
                rain_value = 0.0 if random.random() < 0.72 else round(random.random() * 7.5, 1)
                Reading.objects.create(
                    station=station,
                    metric="rain",
                    timestamp=ts,
                    value=rain_value,
                )

        self.stdout.write(self.style.SUCCESS("Dados simulados criados com sucesso!"))