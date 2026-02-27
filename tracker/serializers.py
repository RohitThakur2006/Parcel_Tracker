from rest_framework import serializers 
from .models import Package, Checkpoint
class CheckpointSerializer(serializers.ModelSerializer):
    class Meta:
        model=Checkpoint
        fields="__all__"

class MiniCheckpointSerializer(serializers.ModelSerializer):
    class Meta:
        model=Checkpoint
        fields=["message"]
    
class PackageSerializer(serializers.ModelSerializer):
    checkpoints=MiniCheckpointSerializer(many=True, read_only=True)
    class Meta:
        model=Package
        fields="__all__"





