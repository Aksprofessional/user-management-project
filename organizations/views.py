from django.shortcuts import render
from rest_framework import viewsets
from .models import Organizations,Employee,Project,Task
from .serializers import OrganizationsSerializer,EmployeeSerializer,ProjectSerializer,TaskSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from django.core.exceptions import ObjectDoesNotExist
from rest_framework.decorators import api_view,permission_classes
from django.contrib.auth.models import User
from rest_framework.response import Response
from rest_framework import serializers,status
from django.utils import timezone
import secrets
from datetime import timedelta
# Create your views here.

#class RegistrationViewSet(viewsets.ModelViewSet):

class OrganizationsViewSet(viewsets.ModelViewSet):
    serializer_class=OrganizationsSerializer
    permission_classes=[IsAuthenticated]

    def get_queryset(self):
        #getting current logged in user
        curr_profile=Employee.objects.get(user=self.request.user)
        curr_org=curr_profile.organization
        #returning the organization using filter which current user belongs to.Prevents user to see any other organizations data.
        return Organizations.objects.filter(id=curr_org.id)

    #override serializer.save() u want to save your own custom fields
    #hooks into creation process b4 data is saved into db.
    def perform_create(self, serializer):
        #save it in db and create instance in org
        organization=serializer.save()
        
        #create employee in emloyee db table as admin
        Employee.objects.create(user=self.request.user,organization=organization,is_admin=True)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def register_employee(request):
    manager=Employee.objects.get(user=request.user)

    #creates the new user in User
    new_user=User.objects.create_user(
        username=request.data['username'],
        password=request.data['password']
    )

    Employee.objects.create(
        user=new_user,
        organization=manager.organization,
        is_admin=request.data.get('is_admin',False)
    )

    return Response({"message":"employee added"})

@api_view(['POST'])
@permission_classes([])
def generate_link(request):
    username=request.data.get('username')
    user=User.objects.get(username=username)

    employee_profile=Employee.objects.get(user=user)

    random_token=secrets.token_hex(16)
    #set rest token with random string u generated
    employee_profile.reset_token=random_token
    #save current time
    employee_profile.token_created_at=timezone.now()
    employee_profile.save()

    link=f"http://127.0.0.1:8000/api/reset_password/{random_token}/"
    print(link)

    return Response({
        'message':'Reset password link has been generated.'
    })

@api_view(['POST'])
@permission_classes([])
def reset_password(request,token):
    username=request.data.get('username')
    new_password=request.data.get('password')

    #exception handling if the entered token isnt same as in db
    try:
        employee_profile=Employee.objects.get(reset_token=token)
    except ObjectDoesNotExist:
        return Response(
            {'error':'Invalid token or path'},
            status=status.HTTP_400_BAD_REQUEST
        )


    #expiration of token if timr exceeds one hour
    if timezone.now() > employee_profile.token_created_at + timedelta(hours=1):
        employee_profile.reset_token=""
        employee_profile.save()
        return Response(
            {'error':'The link has expired.'},
            status=status.HTTP_400_BAD_REQUEST)

    #sets the password using set password which hashes it accordingly
    user=employee_profile.user
    user.set_password(new_password)
    user.save()

    #link will not work after one use.setting it blank after one use.
    employee_profile.reset_token=""
    employee_profile.save()

    return Response({
        'message':'Pasword has been changed.'
    })


class EmployeeViewSet(viewsets.ModelViewSet):
    serializer_class=EmployeeSerializer
    permission_classes=[IsAuthenticated]
    
    #only get employees which belong to current organization.
    def get_queryset(self):
        try:
            user=self.request.user
            employee_profile=Employee.objects.get(user=user)
            return Employee.objects.filter(organization=employee_profile.organization)
        except Employee.DoesNotExist:
            raise PermissionDenied("you don't belong to this organization")
    
    def perform_create(self,serializer):
        try:
            user=self.request.user
            admin=Employee.objects.get(user=user)
            if not admin.is_admin:
                raise PermissionDenied("Only admin can add.")
            serializer.save(organization=admin.organization)
        except Employee.DoesNotExist:
            raise PermissionDenied("can not add employees")


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class=ProjectSerializer
    permission_classes=[IsAuthenticated]
    
    def get_queryset(self):
        user=self.request.user
        try:
            employee_profile=Employee.objects.get(user=user)
            return Project.objects.filter(organization=employee_profile.organization)
        except Employee.DoesNotExist:
            raise PermissionDenied("you do not belong to current organization")
    
    def perform_create(self, serializer):
        try:
            user=self.request.user
            employee_profile=Employee.objects.get(user=user)
            serializer.save(organization=employee_profile.organization)
        except Employee.DoesNotExist:
            raise PermissionDenied("can not create projects without active employee")

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class=TaskSerializer
    permission_classes=[IsAuthenticated]
    
    def get_queryset(self):
        user=self.request.user
        try:
            employee_profile=Employee.objects.get(user=user)
            #using a double underscore notation to search across relations as task has relation with project and then project has relation with organization.
            return Task.objects.filter(project__organization=employee_profile.organization)
        except Employee.DoesNotExist:
            raise PermissionDenied("No employee profile found.") 
    
    def perform_create(self, serializer):
        # try:
        #     user=self.request.user
        #     Employee.objects.get(user=user)
        #     serializer.save()
        # except Employee.DoesNotExist:
        #     raise PermissionDenied("Current Task can't be assigned to employee as employee isn't a member of organization")

        manager_profile=Employee.objects.get(user=self.request.user)
        manager_org=manager_profile.organization

        chosen_project=serializer.validated_data.get('project')
        chosen_employee_list=serializer.validated_data.get('assigned_to',[])

        #checks for assigning the project to employees who belongs to that organization only.
        if chosen_project.organization != manager_org:
            raise serializers.ValidationError("This project doesnt belong to your organization.")
        for employee in chosen_employee_list:
            if employee.organization !=manager_org:
                raise serializers.ValidationError("This employee isnt of current organization")
        serializer.save()