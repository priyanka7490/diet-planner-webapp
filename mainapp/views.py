from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from datetime import date, timedelta
import json
from .models import Meal, DietTip, DietProfile, WeightLog, MealLog, GamificationProfile


# ── Index (public) ────────────────────────────────────────
def index(request):
    latest_tips = DietTip.objects.all().order_by('-id')[:3]
    return render(request, 'index.html', {'latest_tips': latest_tips})


# ── Meal Planner (login required) ────────────────────────
@login_required(login_url='/login/')
def meal_planner(request):
    day_order = {'Monday':1,'Tuesday':2,'Wednesday':3,'Thursday':4,'Friday':5,'Saturday':6,'Sunday':7}
    all_meals = sorted(Meal.objects.all(), key=lambda m: day_order.get(m.day, 99))
    context = {'all_meals': all_meals}
    return render(request, 'meal_planner.html', context)


# ── Calorie Calculator ────────────────────────────────────
def calorie_calculator(request):
    return render(request, 'calorie_calculator.html')


# ── Diet Tips ─────────────────────────────────────────────
def diet_tips(request):
    tips = DietTip.objects.all()
    return render(request, 'diet_tips.html', {'tips': tips})

def tip_detail(request, tip_id):
    tip = get_object_or_404(DietTip, id=tip_id)
    other_tips = DietTip.objects.exclude(id=tip_id)[:3]
    return render(request, 'tip_detail.html', {'tip': tip, 'other_tips': other_tips})

def health_tools(request):
    return render(request, 'health_tools.html')


# ── Contact ───────────────────────────────────────────────
def contact(request):
    return render(request, 'contact.html')


# ── Signup ────────────────────────────────────────────────
def signup_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('index')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})


# ── Login ─────────────────────────────────────────────────
def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('index')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


# ── Logout ────────────────────────────────────────────────
def logout_view(request):
    logout(request)
    return redirect('index')


# ══════════════════════════════════════════════════════════
# SmartNutri AI – Calculation Engine
# ══════════════════════════════════════════════════════════

ACTIVITY_MULTIPLIERS = {'sedentary':1.2, 'moderate':1.55, 'active':1.725}

MACRO_SPLITS = {
    'ectomorph': {'loss':(0.30,0.45,0.25),'gain':(0.25,0.55,0.20),'maintain':(0.28,0.50,0.22)},
    'mesomorph': {'loss':(0.35,0.40,0.25),'gain':(0.30,0.45,0.25),'maintain':(0.30,0.45,0.25)},
    'endomorph': {'loss':(0.40,0.30,0.30),'gain':(0.35,0.40,0.25),'maintain':(0.35,0.38,0.27)},
}

SAMPLE_MEALS = {
    'loss':     [{'meal':'Breakfast','item':'Greek yogurt + berries','kcal':280},{'meal':'Lunch','item':'Grilled chicken salad','kcal':420},{'meal':'Snack','item':'Apple + almonds','kcal':160},{'meal':'Dinner','item':'Baked salmon + quinoa','kcal':500}],
    'gain':     [{'meal':'Breakfast','item':'Oats + banana + peanut butter','kcal':520},{'meal':'Lunch','item':'Brown rice + chicken breast','kcal':680},{'meal':'Snack','item':'Protein shake + banana','kcal':340},{'meal':'Dinner','item':'Pasta + lean beef bolognese','kcal':720}],
    'maintain': [{'meal':'Breakfast','item':'Scrambled eggs + toast','kcal':380},{'meal':'Lunch','item':'Tuna wrap + greens','kcal':480},{'meal':'Snack','item':'Cottage cheese + cucumber','kcal':140},{'meal':'Dinner','item':'Tofu stir-fry + brown rice','kcal':520}],
}

MOOD_MEALS = {
    'low_energy':  {'rationale':'Complex carbs for sustained energy.','meals':[{'name':'Oatmeal + banana + honey','kcal':320},{'name':'Sweet potato & lentil soup','kcal':380},{'name':'Brown rice bowl + roasted veggies','kcal':420}]},
    'stressed':    {'rationale':'Light comfort meals to ease cortisol.','meals':[{'name':'Warm lentil soup + bread','kcal':350},{'name':'Avocado toast + poached egg','kcal':380},{'name':'Greek yogurt parfait + walnuts','kcal':290}]},
    'workout_day': {'rationale':'High protein for performance & recovery.','meals':[{'name':'Grilled chicken + quinoa','kcal':520},{'name':'Protein shake + banana','kcal':320},{'name':'Tuna & sweet potato bowl','kcal':480}]},
    'light_day':   {'rationale':'Low-cal nutritious meals for rest days.','meals':[{'name':'Mixed salad + grilled salmon','kcal':320},{'name':'Cucumber & hummus snack','kcal':180},{'name':'Steamed fish + bok choy + rice','kcal':380}]},
}

def _calc_bmi(weight_kg, height_cm):
    return round(weight_kg / ((height_cm / 100) ** 2), 1)

def _calc_bmr(weight_kg, height_cm, age, gender):
    if gender == 'M':
        return round(10*weight_kg + 6.25*height_cm - 5*age + 5, 1)
    return round(10*weight_kg + 6.25*height_cm - 5*age - 161, 1)

def _get_risk(bmi):
    if bmi < 18.5:
        return {'risk_level':'low','color':'#3498db','label':'Underweight','suggestion':'Your BMI is below healthy range. Consider a calorie surplus plan.'}
    elif bmi < 25:
        return {'risk_level':'low','color':'#2ecc71','label':'Healthy Weight','suggestion':'Great work! Maintain your current habits and balanced macros.'}
    elif bmi < 30:
        return {'risk_level':'moderate','color':'#f39c12','label':'Overweight','suggestion':'Moderate risk. A 500 kcal daily deficit + 150 min/week exercise will help.'}
    return {'risk_level':'high','color':'#e74c3c','label':'Obese','suggestion':'High risk. Please consult a doctor or registered dietitian.'}


# ══════════════════════════════════════════════════════════
# NourishMe AI – Dashboard + API Views
# ══════════════════════════════════════════════════════════

# ── Dashboard Page ────────────────────────────────────────
@login_required(login_url='/login/')
def smartnutri_dashboard(request):
    return render(request, 'smartnutri_dashboard.html', {'user': request.user})


# ── API 1: Calculate Diet Twin ────────────────────────────
@login_required
@csrf_exempt
@require_http_methods(['POST'])
def api_diet_twin_calculate(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)

    required = ['age','gender','height_cm','weight_kg','target_weight','activity','body_type','goal']
    for f in required:
        if f not in data:
            return JsonResponse({'success': False, 'error': f'Missing: {f}'}, status=400)

    try:
        age    = int(data['age'])
        gender = str(data['gender']).upper()
        h      = float(data['height_cm'])
        w      = float(data['weight_kg'])
        tw     = float(data['target_weight'])
        act    = data['activity']
        bt     = data['body_type']
        goal   = data['goal']
    except (ValueError, TypeError) as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

    bmi       = _calc_bmi(w, h)
    bmr       = _calc_bmr(w, h, age, gender)
    tdee      = round(bmr * ACTIVITY_MULTIPLIERS.get(act, 1.2), 1)
    adj       = {'loss':-500, 'gain':+500, 'maintain':0}.get(goal, 0)
    target    = round(tdee + adj, 1)
    p_pct, c_pct, f_pct = MACRO_SPLITS[bt][goal]
    protein_g = round((target * p_pct) / 4, 1)
    carbs_g   = round((target * c_pct) / 4, 1)
    fats_g    = round((target * f_pct) / 9, 1)
    weeks     = round(abs(w - tw) / 0.5, 1) if abs(w - tw) >= 0.5 and goal != 'maintain' else 0
    risk      = _get_risk(bmi)

    DietProfile.objects.update_or_create(
        user=request.user,
        defaults={
            'age':age,'gender':gender,'height_cm':h,'weight_kg':w,
            'target_weight':tw,'activity':act,'body_type':bt,'goal':goal,
            'bmi':bmi,'bmr':bmr,'tdee':tdee,'calorie_target':target,
            'protein_g':protein_g,'carbs_g':carbs_g,'fats_g':fats_g,'weeks_to_goal':weeks,
        }
    )

    return JsonResponse({'success': True, 'data': {
        'bmi':bmi,'bmr':bmr,'tdee':tdee,'calorie_target':target,
        'protein_g':protein_g,'carbs_g':carbs_g,'fats_g':fats_g,
        'weeks_to_goal':weeks,'health_risk':risk,
        'sample_meal_plan': SAMPLE_MEALS[goal],
    }})


# ── API 2: Weight Log ─────────────────────────────────────
@login_required
@csrf_exempt
@require_http_methods(['GET','POST'])
def api_weight_log(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            w    = float(data['weight_kg'])
        except Exception:
            return JsonResponse({'success': False, 'error': 'Invalid data'}, status=400)
        WeightLog.objects.create(user=request.user, weight_kg=w)
        return JsonResponse({'success': True, 'weight_kg': w, 'logged_at': str(date.today())})

    logs = WeightLog.objects.filter(user=request.user).order_by('logged_at')[:30]
    return JsonResponse({'success': True, 'data': [
        {'date': str(l.logged_at), 'weight': l.weight_kg} for l in logs
    ]})


# ── API 3: Mood Meals ─────────────────────────────────────
@login_required
@require_http_methods(['GET'])
def api_mood_meals(request):
    mood = request.GET.get('mood', '').strip()
    if mood not in MOOD_MEALS:
        return JsonResponse({'success': False, 'error': 'Invalid mood'}, status=400)
    return JsonResponse({'success': True, 'data': MOOD_MEALS[mood]})


# ── API 4: Log Meal + Gamification ───────────────────────
@login_required
@csrf_exempt
@require_http_methods(['POST'])
def api_meal_log(request):
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)

    MealLog.objects.create(
        user=request.user,
        meal_type=data.get('meal_type', 'snack'),
        meal_name=data.get('meal_name', ''),
        calories=float(data.get('calories', 0)),
        protein_g=float(data.get('protein_g', 0)),
    )

    g, _ = GamificationProfile.objects.get_or_create(user=request.user)
    points_added = 10

    today = date.today()
    if g.last_log_date == today - timedelta(days=1):
        g.streak_days += 1
    elif g.last_log_date != today:
        g.streak_days = 1
    g.last_log_date = today

    if data.get('within_calories'):
        points_added += 20
    if g.streak_days >= 7:
        points_added += 50
        g.badge_seven_day = True
    if float(data.get('protein_g', 0)) >= 30:
        g.badge_protein_pro = True

    g.points += points_added
    g.save()

    return JsonResponse({'success': True, 'gamification': {
        'points_added':    points_added,
        'total_points':    g.points,
        'streak_days':     g.streak_days,
        'badges_unlocked': [b for b, v in [
            ('protein_pro', g.badge_protein_pro),
            ('seven_day',   g.badge_seven_day),
        ] if v],
    }})


# ── API 5: Gamification Data ──────────────────────────────
@login_required
@require_http_methods(['GET'])
def api_gamification(request):
    g, _ = GamificationProfile.objects.get_or_create(user=request.user)
    return JsonResponse({'success': True, 'data': {
        'points':      g.points,
        'streak_days': g.streak_days,
        'badges': {
            'protein_pro':    g.badge_protein_pro,
            'hydration_hero': g.badge_hydration_hero,
            'seven_day':      g.badge_seven_day,
        },
    }})
