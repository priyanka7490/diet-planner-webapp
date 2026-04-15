from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('meal-planner/', views.meal_planner, name='meal_planner'),
    path('calorie-calculator/', views.calorie_calculator, name='calorie_calculator'),
    path('diet-tips/', views.diet_tips, name='diet_tips'),
    path('diet-tips/<int:tip_id>/', views.tip_detail, name='tip_detail'),
    path('health-tools/', views.health_tools, name='health_tools'), 
    path('contact/', views.contact, name='contact'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.smartnutri_dashboard, name='smartnutri_dashboard'),
    path('api/diet-twin/calculate/', views.api_diet_twin_calculate, name='api_diet_twin_calculate'),
    path('api/weight-log/', views.api_weight_log, name='api_weight_log'),
    path('api/mood-meals/', views.api_mood_meals, name='api_mood_meals'),
    path('api/meal-log/', views.api_meal_log, name='api_meal_log'),
    path('api/gamification/', views.api_gamification, name='api_gamification'),
]
