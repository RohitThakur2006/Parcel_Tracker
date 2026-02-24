from rest_framework import serializers 
from .models import Package, Checkpoint
class PackageSerializer(serializers.ModelSerializer):
    class Meta:
        model=Package
        fields="__all__"

class CheckpointSerializer(serializers.ModelSerializer):
    class Meta:
        model=Checkpoint
        fields="__all__"


