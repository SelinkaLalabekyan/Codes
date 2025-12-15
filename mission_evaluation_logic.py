# 1. Define the parameters for a specific mission test case
TEST_USER = "Alex Petrosyan"
TEST_SCORE = 0.78  # Simulated result from the ML model (0.0 to 1.0)
TEST_GPS_MATCH = True # Simulated result from Geo-Validation (True/False)

# 2. Define the core processing function
def evaluate_cleanup_mission(user, score, is_gps_valid):
    """
    Simulates the core mission approval logic based on score and GPS.
    """
    MINIMUM_SUCCESS_SCORE = 0.60
    
    # Check 1: Must pass Geo-Validation
    if not is_gps_valid:
        return f"Mission for {user} was REJECTED: GPS Warning (photos were too far apart)."
    
    # Check 2: Must meet the Minimum Cleanup Score (ML Model Check)
    if score >= MINIMUM_SUCCESS_SCORE:
        # Calculate a simple point reward based on the score
        points = int(score * 100)  # e.g., 0.78 score grants 78 points
        return f"Mission for {user} was APPROVED! Awarded {points} EcoPoints."
    else:
        return f"Mission for {user} was REJECTED: Cleanup Score ({score:.2f}) was too low."

# 3. Run the test case and print the result
print("--- Clarity Map Mission Simulation ---")

# Run the evaluation with the test parameters
mission_result = evaluate_cleanup_mission(TEST_USER, TEST_SCORE, TEST_GPS_MATCH)
print(mission_result)

# --- Test a rejection scenario (GPS Failure) ---
print("\n--- Testing a Rejection (Scenario 2) ---")
result_reject_gps = evaluate_cleanup_mission("Maria Sargsyan", 0.95, False) # High score, but GPS fail
print(result_reject_gps)