from rest_framework.routers import DefaultRouter
from .views import OrganizationsViewSet, EmployeeViewSet, ProjectViewSet, TaskViewSet
from django.urls import path,include

router=DefaultRouter()
router.register('organizations',OrganizationsViewSet)
router.register('employee',EmployeeViewSet)
router.register('project',ProjectViewSet)
router.register('task',TaskViewSet)
urlpatterns=[path('',include(router.urls)),]