from rest_framework import serializers
from .models import Organizations, Employee, Project, Task

class OrganizationsSerializer(serializers.ModelSerializer):
    username=serializers.CharField(write_only=True)
    email=serializers.EmailField(write_only=True)
    class Meta:
        model=Organizations
        fields=['id','name','url','address','username','email']

class EmployeeSerializer(serializers.ModelSerializer):
    username=serializers.CharField(source='user.username', read_only=True)
    email=serializers.EmailField(source='user.email', read_only=True)
    class Meta:
        model=Employee
        fields=['id','organization','is_admin','username','email']

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model=Project
        fields="__all__"

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model=Task
        fields="__all__"
