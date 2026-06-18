from rest_framework.routers import DefaultRouter
from .views import OrganizationsViewSet, EmployeeViewSet, ProjectViewSet, TaskViewSet, register_employee,reset_password,generate_link
from django.urls import path,include
from rest_framework.authtoken.views import obtain_auth_token

router=DefaultRouter()
router.register('organizations',OrganizationsViewSet,basename='organizations')
router.register('employee',EmployeeViewSet,basename='employee')
router.register('project',ProjectViewSet,basename='project')
router.register('task',TaskViewSet,basename='task')
urlpatterns=[path('',include(router.urls)), path('login/',obtain_auth_token,name='api_token_auth'),path('register-employee/',register_employee),path('generate-link/',generate_link),path('reset_password/<str:token>/',reset_password)]