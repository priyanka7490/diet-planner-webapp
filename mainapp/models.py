from django.db import models

class Meal(models.Model):
    PLAN_CHOICES = [
        ('balanced', 'Balanced Diet'),
        ('weight-loss', 'Weight Loss'),
        ('high-protein', 'High Protein'),
        ('vegetarian', 'Vegetarian'),
        ('mediterranean', 'Mediterranean'),
    ]
    
    day = models.CharField(max_length=10) # e.g., 'Monday'
    plan_type = models.CharField(max_length=20, choices=PLAN_CHOICES)
    breakfast = models.CharField(max_length=200)
    lunch = models.CharField(max_length=200)
    dinner = models.CharField(max_length=200)
    calories = models.IntegerField(help_text="Total calories for the day", default=0)

    def __str__(self):
        return f"{self.plan_type} - {self.day}"

class DietTip(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()

    def __str__(self):
        return self.title

    # ── SmartNutri AI Models ──────────────────────────────────

from django.contrib.auth.models import User

class DietProfile(models.Model):
    ACTIVITY_CHOICES  = [('sedentary','Sedentary'),('moderate','Moderate'),('active','Active')]
    BODY_TYPE_CHOICES = [('ectomorph','Ectomorph'),('mesomorph','Mesomorph'),('endomorph','Endomorph')]
    GOAL_CHOICES      = [('loss','Weight Loss'),('gain','Weight Gain'),('maintain','Maintenance')]

    user          = models.OneToOneField(User, on_delete=models.CASCADE, related_name='diet_profile')
    age           = models.PositiveIntegerField()
    gender        = models.CharField(max_length=1)
    height_cm     = models.FloatField()
    weight_kg     = models.FloatField()
    target_weight = models.FloatField()
    activity      = models.CharField(max_length=20, choices=ACTIVITY_CHOICES)
    body_type     = models.CharField(max_length=20, choices=BODY_TYPE_CHOICES)
    goal          = models.CharField(max_length=20, choices=GOAL_CHOICES)
    bmi           = models.FloatField(null=True, blank=True)
    bmr           = models.FloatField(null=True, blank=True)
    tdee          = models.FloatField(null=True, blank=True)
    calorie_target= models.FloatField(null=True, blank=True)
    protein_g     = models.FloatField(null=True, blank=True)
    carbs_g       = models.FloatField(null=True, blank=True)
    fats_g        = models.FloatField(null=True, blank=True)
    weeks_to_goal = models.FloatField(null=True, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} – Diet Profile"


class WeightLog(models.Model):
    user      = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weight_logs')
    weight_kg = models.FloatField()
    logged_at = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['logged_at']

    def __str__(self):
        return f"{self.user.username} – {self.logged_at} – {self.weight_kg}kg"


class MealLog(models.Model):
    MEAL_TYPE_CHOICES = [('breakfast','Breakfast'),('lunch','Lunch'),('dinner','Dinner'),('snack','Snack')]

    user      = models.ForeignKey(User, on_delete=models.CASCADE, related_name='meal_logs')
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES)
    meal_name = models.CharField(max_length=200)
    calories  = models.FloatField()
    protein_g = models.FloatField(default=0)
    logged_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} – {self.meal_name}"


class GamificationProfile(models.Model):
    user                     = models.OneToOneField(User, on_delete=models.CASCADE, related_name='gamification')
    points                   = models.IntegerField(default=0)
    streak_days              = models.IntegerField(default=0)
    last_log_date            = models.DateField(null=True, blank=True)
    badge_protein_pro        = models.BooleanField(default=False)
    badge_hydration_hero     = models.BooleanField(default=False)
    badge_seven_day          = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} – {self.points}pts"