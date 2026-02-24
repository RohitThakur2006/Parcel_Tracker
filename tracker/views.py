from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Package, Checkpoint
from .serializers import PackageSerializer, CheckpointSerializer
from rest_framework import status

@api_view(['GET', 'POST'])
def dashboard(request):
    if request.method == "GET":
        packages=Package.objects.all()
        serializers=PackageSerializer(packages, many=True)
        return Response(serializers.data)
    
    if request.method == "POST":
        serializer=PackageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        else: 
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        

@api_view(['GET', 'PUT', 'DELETE'])
def package_detail(request, pk):
    try:
        package=Package.objects.get(pk=pk)
    except Package.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer=PackageSerializer(package)
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        package.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    elif request.method == 'PUT':
        serializer=PackageSerializer(package, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        