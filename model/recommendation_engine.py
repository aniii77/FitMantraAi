"""
Recommendation Engine - Antigravity Coach Logic
Generates personalised weekly workout plans and Indian diet suggestions
based on strict Antigravity logic.
"""

from typing import Any
import random

# ──────────────────────────────────────────────
# Toolkits
# ──────────────────────────────────────────────

HOME_WORKOUT_TOOLKIT = {
    "upper_body": ["Push-ups", "Wide push-ups", "Diamond push-ups", "Tricep dips", "Pull-ups", "Chin-ups", "Plank shoulder taps"],
    "push": ["Push-ups", "Wide push-ups", "Diamond push-ups", "Incline push-ups", "Decline push-ups", "Tricep dips"],
    "pull": ["Pull-ups", "Chin-ups", "Inverted rows", "Superman holds", "Back extensions"],
    "lower_body": ["Squats", "Lunges", "Reverse lunges", "Glute bridges", "Calf raises", "Wall sit", "Jump squats"],
    "core": ["Plank", "Side plank", "Crunches", "Mountain climbers", "Leg raises", "Bicycle crunches"],
    "cardio": ["Jumping jacks", "Burpees", "High knees", "Skipping", "Jogging in place"],
}

GYM_WORKOUT_TOOLKIT = {
    "upper_body": ["Bench press", "Dumbbell press", "Lat pulldown", "Cable rows", "Shoulder press", "Lateral raises", "Bicep curls", "Tricep pushdowns"],
    "push": ["Bench press", "Incline dumbbell press", "Overhead press", "Lateral raises", "Tricep pushdowns", "Dumbbell flyes"],
    "pull": ["Lat pulldown", "Seated cable rows", "Pull-ups", "Barbell curls", "Face pulls", "Dumbbell rows"],
    "lower_body": ["Barbell squats", "Leg press", "Romanian deadlifts", "Leg extensions", "Leg curls", "Walking lunges", "Calf raises"],
    "core": ["Cable crunches", "Hanging leg raises", "Plank", "Russian twists", "Ab wheel rollouts"],
    "cardio": ["Treadmill running", "Rowing machine", "Cycling", "Stair climber", "Elliptical"],
}

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# ──────────────────────────────────────────────
# Workout Plan Generator
# ──────────────────────────────────────────────

def _get_exercises(location: str, category: str, count: int) -> list:
    toolkit = HOME_WORKOUT_TOOLKIT if location.lower() == "home" else GYM_WORKOUT_TOOLKIT
    pool = list(toolkit.get(category, toolkit["cardio"]))
    random.shuffle(pool)
    # Return `count` items cycling through the pool
    return (pool * ((count // len(pool)) + 1))[:count]

def _weekly_template(goal: str, level: str, gender: str, location: str) -> list[dict]:
    # Determine Frequency
    # Beginner: 3 days, Intermediate: 4 days, Advanced: 5 days
    if level == "beginner":
        days_on = [0, 2, 4]  # M, W, F
    elif level == "intermediate":
        days_on = [0, 1, 3, 4] # M, T, Th, F
    else: # advanced
        days_on = [0, 1, 2, 4, 5] # M, T, W, F, S

    # Determine split based on gender/goal
    split_logic = []
    
    if gender.lower() == "male":
        if goal == "fat_loss":
            # Full-body circuits, compound lifts, HIIT
            split_logic = [{"type": "Full Body Circuit + HIIT", "upper":2, "lower":2, "cardio":2, "reps": "3 circuits (15 reps each)"}] * 7
        elif goal == "muscle_gain":
            # Push / Pull / Legs split, 8-12 rep range
            split_logic = [
                {"type": "Push (Chest/Shoulders/Triceps)", "push":5, "pull":0, "upper":0, "lower":0, "cardio":0, "reps": "3 sets of 8-12 reps"},
                {"type": "Pull (Back/Biceps)", "push":0, "pull":5, "upper":0, "lower":0, "cardio":0, "reps": "3 sets of 8-12 reps"},
                {"type": "Legs", "upper":0, "lower":5, "cardio":0, "reps": "3 sets of 8-12 reps"},
            ]
        elif goal == "strength":
            # Heavy compound lifts 5x5
            split_logic = [
                {"type": "Heavy Push/Squat", "push":3, "pull":0, "upper":0, "lower":2, "cardio":0, "reps": "5 sets of 5 reps"},
                {"type": "Heavy Pull/Deadlift", "push":0, "pull":3, "upper":0, "lower":2, "cardio":0, "reps": "5 sets of 5 reps"},
            ]
        else: # endurance / general fitness
            # Supersets, short rest (30-45 sec), 15-20 reps
            split_logic = [{"type": "Endurance Superset", "upper":3, "lower":3, "cardio":2, "core":2, "reps": "4 sets of 15-20 reps"}] * 7
            
    else: # Female
        if goal == "fat_loss":
            # Full-body circuits, low-impact cardio, core focus
            split_logic = [{"type": "Full Body Circuit + Core", "upper":2, "lower":2, "cardio":2, "core":2, "reps": "3 circuits (15 reps each)"}] * 7
        elif goal == "muscle_gain":
            # Glute-focused compound lifts, upper-body toning, 10-15 reps
            split_logic = [
                {"type": "Glutes & Hamstrings", "upper":0, "lower":5, "cardio":0, "reps": "3 sets of 10-15 reps"},
                {"type": "Upper Body Toning & Core", "upper":4, "lower":0, "core":3, "cardio":0, "reps": "3 sets of 10-15 reps"},
                {"type": "Quads & Calves", "upper":0, "lower":5, "cardio":0, "reps": "3 sets of 10-15 reps"},
            ]
        elif goal == "strength":
            # Compound lifts with strong emphasis on form
            split_logic = [
                {"type": "Lower Body Strength", "upper":0, "lower":5, "cardio":0, "reps": "4 sets of 6-8 reps"},
                {"type": "Upper Body Strength", "upper":5, "lower":0, "cardio":0, "reps": "4 sets of 6-8 reps"},
            ]
        else: # endurance
            # Bodyweight flows, yoga mobility, sustained cardio
            split_logic = [{"type": "Endurance Flow & Cardio", "upper":2, "lower":2, "cardio":4, "reps": "Active flow (45s work, 15s rest)"}] * 7

    # Extend split logic to 7 days to loop over
    split_cycle = (split_logic * 6)

    template = []
    workout_idx = 0
    for day_idx in range(7):
        if day_idx in days_on:
            cfg = split_cycle[workout_idx]
            workout_idx += 1
            
            ex_list = []
            if cfg.get("push", 0) > 0:
                ex_list.extend(f"{e} - {cfg['reps']}" for e in _get_exercises(location, "push", cfg["push"]))
            if cfg.get("pull", 0) > 0:
                ex_list.extend(f"{e} - {cfg['reps']}" for e in _get_exercises(location, "pull", cfg["pull"]))
            if cfg.get("upper", 0) > 0:
                ex_list.extend(f"{e} - {cfg['reps']}" for e in _get_exercises(location, "upper_body", cfg["upper"]))
            if cfg.get("lower", 0) > 0:
                ex_list.extend(f"{e} - {cfg['reps']}" for e in _get_exercises(location, "lower_body", cfg["lower"]))
            if cfg.get("core", 0) > 0:
                ex_list.extend(f"{e} - {cfg['reps']}" for e in _get_exercises(location, "core", cfg["core"]))
            if cfg.get("cardio", 0) > 0:
                ex_list.extend(f"{e} - 5-10 mins" for e in _get_exercises(location, "cardio", cfg["cardio"]))
            
            template.append({
                "day": DAYS[day_idx],
                "type": cfg["type"],
                "duration": "45-60 min",
                "intensity": "High" if "strength" in goal else "Moderate/High",
                "exercises": ["Warm-up (5 min light cardio + dynamic stretch)"] + ex_list + ["Cool-down (5 min static stretch)"]
            })
        else:
            template.append({
                "day": DAYS[day_idx],
                "type": "Rest / Active Recovery",
                "duration": "15-20 min",
                "intensity": "Rest",
                "exercises": ["Light walking", "Gentle stretching / Yoga", "Hydration and recovery"]
            })

    return template

def generate_workout_plan(goal: str, level: str, risk_factors: dict, gender: str, location: str) -> dict:
    """
    Generate Workout Plan
    """
    template = _weekly_template(goal, level, gender, location)
    
    warnings = []
    if risk_factors.get("fatigue"):
        warnings.append("⚠️ Fatigue detected: Sleep 7-9 hours. If feeling too tired, scale back weights by 20%.")
    if risk_factors.get("cardio_risk"):
        warnings.append("🚨 Cardio risk detected: Keep heart rate moderate. Avoid maximum intensity bursts. Consult physician.")
    if risk_factors.get("injury_zones"):
        warnings.append(f"⚠️ Injury concern ({', '.join(risk_factors['injury_zones'])}): Skip exercises that cause sharp pain. Focus on form over load.")
        
    tips = [
        "Focus on progressive overload: lightly increase your reps or weight every 2 weeks.",
        "Consistency > Perfection. Don't skip your warm-up and cool-down.",
    ]
    if goal == "muscle_gain":
        tips.append("Mind-Muscle Connection is key. Focus on the squeeze.")
    if goal == "fat_loss":
        tips.append("Your workout builds muscle and health, but fat loss happens in the kitchen.")

    return {"plan": template, "warnings": warnings, "tips": tips}

# ──────────────────────────────────────────────
# Diet Plan Generator
# ──────────────────────────────────────────────

VEGETARIAN_PLAN = {
    "Breakfast (7-9 AM)": [
        "Moong dal chilla + curd [~15g P, ~30g C, ~8g F]",
        "Besan chilla + curd [~12g P, ~35g C, ~10g F]",
        "Paneer bhurji + 1 roti [~16g P, ~20g C, ~14g F]",
        "Oats with milk + banana [~10g P, ~45g C, ~6g F]"
    ],
    "Lunch (1-2 PM)": [
        "Dal + brown rice + palak sabzi [~18g P, ~60g C, ~10g F]",
        "Paneer sabzi + 2 roti + onion-tomato salad [~20g P, ~45g C, ~15g F]",
        "Rajma + rice + curd [~16g P, ~65g C, ~8g F]",
        "Chana masala + 1 roti + salad [~14g P, ~40g C, ~12g F]"
    ],
    "Snack (4-5 PM)": [
        "Peanuts + 1 fruit [~7g P, ~15g C, ~14g F]",
        "Chaas + banana [~5g P, ~30g C, ~2g F]",
        "Boiled chana with lemon and salt [~10g P, ~20g C, ~3g F]",
        "Curd with a pinch of jeera [~6g P, ~8g C, ~4g F]"
    ],
    "Dinner (7-8 PM)": [
        "Paneer + palak curry + 1 roti [~18g P, ~20g C, ~14g F]",
        "Dal + 1 roti (no rice at night) [~12g P, ~25g C, ~6g F]",
        "Curd rice (small portion) + sabzi [~8g P, ~35g C, ~6g F]",
        "Moong dal soup + 1 roti [~10g P, ~20g C, ~5g F]"
    ]
}

NON_VEGETARIAN_PLAN = {
    "Breakfast (7-9 AM)": [
        "2-3 scrambled or boiled eggs + 1 roti [~18g P, ~20g C, ~15g F]",
        "Egg bhurji + 1 roti [~14g P, ~20g C, ~12g F]",
        "Poha + 2 boiled eggs [~15g P, ~40g C, ~12g F]",
        "Oats with milk + 2 boiled eggs (side) [~20g P, ~35g C, ~14g F]"
    ],
    "Lunch (1-2 PM)": [
        "Chicken curry (light) + rice + salad [~30g P, ~45g C, ~12g F]",
        "Dal + rice + fish fry (rohu/catla) [~25g P, ~55g C, ~15g F]",
        "Egg curry + 2 roti + sabzi [~20g P, ~40g C, ~16g F]",
        "Chicken stir-fry + 1 roti + onion-tomato salad [~35g P, ~20g C, ~10g F]"
    ],
    "Snack (4-5 PM)": [
        "2 boiled eggs + nimbu pani [~12g P, ~5g C, ~10g F]",
        "Peanuts + chaas [~10g P, ~12g C, ~14g F]",
        "Banana + glass of milk [~8g P, ~40g C, ~8g F]"
    ],
    "Dinner (7-8 PM)": [
        "Grilled/tandoori chicken + 1 roti + sabzi [~35g P, ~20g C, ~12g F]",
        "Fish curry + 1 roti (skip rice) [~25g P, ~20g C, ~10g F]",
        "Egg bhurji + 1 roti + salad [~14g P, ~20g C, ~12g F]",
        "Dal + palak + 1 roti [~12g P, ~25g C, ~6g F]"
    ]
}

def generate_diet_plan(goal: str, risk_factors: dict, bmi_category: str, diet_type: str) -> dict:
    
    meals_pool = NON_VEGETARIAN_PLAN if "non" in diet_type.lower() else VEGETARIAN_PLAN
    
    # Scale portions roughly based on goal
    if goal == "fat_loss":
        cals = "Slight calorie deficit (~1500-1800 kcal)"
    elif goal == "muscle_gain":
        cals = "Calorie surplus (~2200-2600 kcal)"
    else:
        cals = "Maintenance (~2000 kcal)"
        
    adjustments = []
    conditions = risk_factors.get("diet_conditions", [])
    if "diabetes" in conditions or "diabetic" in conditions:
        adjustments.append("🩺 Diabetic: Replace white rice with brown rice/millets. Monitor portion sizes.")
    if bmi_category == "obese":
        adjustments.append("📉 Obesity: Manage portion control rigidly, limit liquid calories.")
        
    tips = [
        "Use only common Indian kitchen ingredients.",
        "Maximum 4 main ingredients per meal (spices like turmeric, jeera don't count).",
        "Hydration: Aim for 8-10 glasses of water/day.",
        "Post-workout: Have chaas or nimbu pani to replete electrolytes."
    ]

    return {
        "calories": cals,
        "macros": {"protein": "High", "carbs": "Moderate", "fats": "Moderate"},
        "meal_macros": {},
        "meals": meals_pool,
        "tips": tips,
        "adjustments": adjustments
    }
