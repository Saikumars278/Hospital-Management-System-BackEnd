from django.contrib.auth.models import AbstractBaseUser,BaseUserManager
 
from django.db import models  

class UserManager(BaseUserManager):
   def create_user(self, email, password=None):
    if not email:
     raise ValueError("Users must have an email address")
     
    email = self.normalize_email(email)
    user = self.model(email=email)
    user.set_password(password)
    user.save(using=self._db)
    return user
   
   def create_superuser(self, email, password):
    user = self.create_user(email, password)
    user.is_admin = True
    User.is_superuser = True
    user.save(using=self._db)
    return user
   
class User(AbstractBaseUser):
  email = models.EmailField(unique=True)
  name = models.CharField(max_length =255)
  is_active = models.BooleanField(default=True)
  is_admin = models.BooleanField(default=False)
  dateofbirth=models.DateField(default='2000-08-14')
  address=models.CharField(default='abcd',max_length=255)
  phonenumber=models.CharField(max_length=10,default=1234567891)

  GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
  gender = models.CharField(max_length=1, choices=GENDER_CHOICES,default='M')
  

  objects = UserManager()
  USERNAME_FIELD = 'email'
  

class Doctor(models.Model):
    name=models.CharField(max_length=255)
    department = models.CharField(max_length=50)
    experience=models.IntegerField(default=0)
    count=models.IntegerField(default=0)
    image=models.FileField(upload_to='image/')

class Appointment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    date = models.DateTimeField()
    class Meta:
        unique_together = ('user', 'doctor', 'date')

    def __str__(self):
        return f"{self.user.username} - {self.doctor.name} - {self.date}"

    
