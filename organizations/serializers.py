from rest_framework import serializers
from .models import Organizations, Employee, Project, Task
from django.contrib.auth.models import User 

# class RegistrationSerializer(serializers.ModelSerializer):
#     password=serializers.CharField(write_only=True)
#     class Meta:
#         model=User
#         field=['id','username','passsword']

#     def create(self,validated_data):
#         user=User.objects.create_user(
#             username=validated_data['username'],
#             password=validated_data['password']
#         )
#         return user

class OrganizationsSerializer(serializers.ModelSerializer):
    class Meta:
        model=Organizations
        fields=['id','name','url','address']

class EmployeeSerializer(serializers.ModelSerializer):
    username=serializers.CharField(source='user.username', read_only=True)
    email=serializers.EmailField(source='user.email', read_only=True)
    class Meta:
        model=Employee
        fields=['id','user','organization','is_admin','username','email']
        read_only_fields=['organization']

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model=Project
        fields=['id','name','organization']
        read_only_fields = ['organization']


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = '__all__'
