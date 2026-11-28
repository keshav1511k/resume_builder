from django.urls import path
from .views import *

urlpatterns = [
    path('register/', register, name='register'),
    path('', userlogin, name='userlogin'),
    path('userlogout/', userlogout, name='userlogout'),
    path('profile/', profile, name='profile'),
    path('reset_password/', reset_password, name='reset_password'),
    path('forget_password/', forget_password, name='forget_password'),
    path('update_profile/', update_profile, name= 'update_profile'),
    path('delete_account/', delete_account, name='delete_account'),
]
