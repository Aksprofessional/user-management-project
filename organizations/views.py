from django.shortcuts import render
from rest_framework import viewsets
from .models import Organizations,Employee,Project,Task
from .serializers import OrganizationsSerializer,EmployeeSerializer,ProjectSerializer,TaskSerializer
from rest_framework.permissions import AllowAny
from django.contrib.auth.models import User
# Create your views here.

class OrganizationsViewSet(viewsets.ModelViewSet):
    queryset=Organizations.objects.all()
    serializer_class=OrganizationsSerializer
    permission_classes=[AllowAny]

    def perform_create(self, serializer):
        name=self.request.data.get('name')
        username=self.request.data.get('username')
        address=self.request.data.get('address')
        url=self.request.data.get('url')
        email=self.request.data.get('email')

        company_instance=Organizations.objects.create(name=name,url=url,address=address)

        user_instance=User.objects.create_user(username=username,email=email,password="fake123")

        Employee.objects.create(user=user_instance,organization=company_instance,is_admin=True)

class EmployeeViewSet(viewsets.ModelViewSet):
    queryset=Employee.objects.all()
    serializer_class=EmployeeSerializer

class ProjectViewSet(viewsets.ModelViewSet):
    queryset=Project.objects.all()
    serializer_class=ProjectSerializer

class TaskViewSet(viewsets.ModelViewSet):
    queryset=Task.objects.all()
    serializer_class=TaskSerializer