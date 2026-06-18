from django.db import models
from django.contrib.auth.models import User 

# Create your models here.
class Organizations(models.Model):
    name=models.CharField(max_length=255)
    url=models.URLField()
    address=models.CharField()

    def __str__(self):
        return self.name


class Employee(models.Model):
    organization=models.ForeignKey(Organizations,on_delete=models.CASCADE)
    user=models.OneToOneField(User,on_delete=models.CASCADE)
    is_admin=models.BooleanField(default=True)
    #smthing like read only 

    reset_token=models.CharField(max_length=100,blank=True,null=True)
    token_created_at=models.DateTimeField(blank=True,null=True)
    def __str__(self):
        return f"{self.user.username}"
    

class Project(models.Model):
    name=models.CharField(max_length=100)
    organization=models.ForeignKey(Organizations, on_delete=models.CASCADE, null=True, blank=True)
    assigned_to=models.ManyToManyField(Employee, blank=True)
    
    def __str__(self): 
        return self.name
    
class Task(models.Model):
    title=models.CharField(max_length=200)
    project=models.ForeignKey(Project,on_delete=models.CASCADE)
    assigned_to=models.ManyToManyField(Employee,blank=True)

    def __str__(self):
        return self.title