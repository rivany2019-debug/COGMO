from django.db import models

# Create your models here.
class Stations(models.Model):
    id = models.CharField(max_length=512, unique = True)
    name =  models.CharField(max_length=2048)
    river =  models.CharField(max_length=512)
    municipality = models.CharField(max_length=512)
    active = models.PositiveIntegerField(default = 1)


class Observations(models.Model):
    id = models.BigAutoField(primary_key = True)
    station_id = models.CharField(max_length=512)
    metric = models.CharField(max_length=512)
    observed_at = models.DateField(max_length=512)
    value = models.FloatField()
    unit =  models.CharField(max_length=512)
    source =  models.CharField(max_length=512, default = "synthetic")
    fk = models.ForeignKey("station_id")