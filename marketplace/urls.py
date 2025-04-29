from django.urls import path
from . import views

urlpatterns = [
    path('', views.token_list, name='token_list'),
    path('token/<int:pk>/', views.token_detail, name='token_detail'),
    path('token/create/', views.token_create, name='token_create'),
    path('token/<int:pk>/purchase/', views.token_purchase, name='token_purchase'),
    path('my-tokens/', views.my_tokens, name='my_tokens'),
    path('transactions/', views.transaction_history, name='transaction_history'),
]