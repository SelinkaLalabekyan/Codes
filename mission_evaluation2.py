import math
import random
import json

MAX_DISTANCE_M = 25 

# Base points awarded for a successful mission
BASE_REWARD_POINTS = 50 

# Missions awaiting batch processing (Simulated DB data)
pending_missions = [
    {
        "id": 101,
        "user_id": "Alex P.",
        "pollution_level": "High",
        "lat_before": 40.180,
        "lon_before": 44.510,
        "lat_after": 40.180005, # Distance approx. 0.55m -> PASS
        "lon_after": 44.510,
        "submitted_at": "2025-12-15 14:30"
    },
    {
        "id": 102,
        "user_id": "Maria S.",
        "pollution_level": "Medium",
        "lat_before": 40.200,
        "lon_before": 44.550,
        "lat_after": 40.20025, # Distance approx. 27.75m -> FAIL
        "lon_after": 44.550,
        "submitted_at": "2025-12-15 13:15"
    },
    {
        "id": 103,
        "user_id": "Davit K.",
        "pollution_level": "High",
        "lat_before": 40.150,
        "lon_before": 44.600,
        "lat_after": 40.15001, # Distance approx. 1.1m -> PASS
        "lon_after": 44.600,
        "submitted_at": "2025-12-15 10:00"
    },
    {
        "id": 104,
        "user_id": "Ani H.",
        "pollution_level": "Low",
        "lat_before": 40.220,
        "lon_before": 44.580,
        "lat_after": 40.220001, # Distance approx. 0.11m -> PASS
        "lon_after": 44.580,
        "submitted_at": "2025-12-14 09:10"
    }
]

# --- 2. CORE UTILITY FUNCTIONS ---

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculates the great-circle distance between two points on the Earth 
    (specified in decimal degrees) and returns the result in meters.
    """
    # Earth radius in meters
    R = 6371000.0

    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)

    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad

    # Haversine formula
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    distance = R * c
    return distance

def validate_mission_proximity(mission, max_distance):
    """
    Performs the Geo-Validation check.
    Returns True/False and the distance found.
    """
    distance = haversine_distance(
        mission['lat_before'], mission['lon_before'],
        mission['lat_after'], mission['lon_after']
    )
    
    is_valid = distance <= max_distance
    return is_valid, distance

def predict_improvement_score(mission_id):
    """
    Simulates the ML Model's cleanup improvement prediction.
    Returns a score between 0.3 and 0.95 (for varied test results).
    """
    # Mission 102 (Maria) gets a low score to test the rejection path
    if mission_id == 102:
        return 0.50
    # Mission 104 (Ani) gets a high score to test max points
    if mission_id == 104:
        return 0.92
    
    # All others get a random score to demonstrate complexity
    return round(random.uniform(0.65, 0.85), 2)

def calculate_and_finalize_reward(score, pollution_level):
    """
    Calculates the final EcoPoints based on ML score and pollution level bonus.
    """
    # 1. Base Score
    point_reward = int(score * BASE_REWARD_POINTS) 
    
    # 2. Add Pollution Level Bonus
    bonus = 0
    if pollution_level == "High":
        bonus = 15
    elif pollution_level == "Medium":
        bonus = 5
    
    final_points = point_reward + bonus
    return final_points, bonus

# --- 3. MAIN BATCH PROCESSING LOGIC ---

def run_batch_review(missions_list, max_dist_limit):
    """
    Iterates through all missions, runs validation, and determines approval status.
    """
    results = []
    
    print("\n" + "="*50)
    print("      CLARITY MAP BATCH MISSION REVIEW")
    print(f"      MAX GPS DIFF: {max_dist_limit} meters")
    print("="*50 + "\n")

    for mission in missions_list:
        
        # --- Step 1: Geo-Validation ---
        is_valid_geo, distance = validate_mission_proximity(mission, max_dist_limit)
        
        if not is_valid_geo:
            status = "REJECTED (GEO FAIL)"
            message = f"Distance ({distance:.2f}m) exceeds {max_dist_limit}m."
            points = 0
            score = "N/A"
            
        else:
            # --- Step 2: ML Inference ---
            score = predict_improvement_score(mission['id'])
            
            # --- Step 3: Final Decision based on ML Score ---
            if score >= 0.60:
                points, bonus = calculate_and_finalize_reward(score, mission['pollution_level'])
                status = "APPROVED"
                message = f"Score: {score:.2f} | Points: {points} (Base +{bonus} Bonus)"
            else:
                status = "REJECTED (ML SCORE)"
                message = f"Cleanup Score ({score:.2f}) too low (Required 0.60)."
                points = 0

        # --- Step 4: Record and Print Result ---
        mission_record = {
            "id": mission['id'],
            "user": mission['user_id'],
            "status": status,
            "points": points,
            "geo_dist_m": round(distance, 2),
            "final_message": message
        }
        results.append(mission_record)
        
        # Print a clean, formatted line report
        print(f"Mission #{mission_record['id']} ({mission_record['user']}):")
        print(f"  -> STATUS: {mission_record['status']}")
        print(f"  -> DETAILS: {mission_record['final_message']}")
        print(f"  -> GEO Check: {mission_record['geo_dist_m']}m {'(FAIL)' if not is_valid_geo else '(PASS)'}\n")
        
    return results

# --- 4. EXECUTION START POINT ---

if __name__ == '__main__':
    
    final_report = run_batch_review(pending_missions, MAX_DISTANCE_M)
    
    # Print the full, structured JSON report at the end
    print("="*50)
    print("     FULL BATCH REPORT (JSON FORMAT)")
    print("="*50)
    print(json.dumps(final_report, indent=4))