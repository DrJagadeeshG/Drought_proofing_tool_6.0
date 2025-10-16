"""
Recharge capacity calculations for drought proofing tool

@author: Dr. Jagadeesh, Consultant, IWMI
"""

# ========================================
# FILE PURPOSE: Calculates recharge capacity from water harvesting structures including surface areas and infiltration rates
# ========================================
from shared.utilities import to_float
from shared.intervention_discovery import discover_interventions_from_csv, get_intervention_data_from_csv
from shared.intervention_registry import get_intervention_category, get_parameters_for_intervention, get_variable_name


# recharge_capacity.py - Function 001: Calculates recharge capacity for water harvesting structures
# Interactions: calc_surface_area, calc_added_monthly_recharge, shared.utilities.to_float
def calc_recharge_capacity(supply_interventions, master_path, scenario_num):
    """
    Calculate recharge capacity from supply interventions using categories.

    Categories determine structure behavior:
    - supply_no_depth_no_inf: Direct injection (e.g., wells)
    - supply_no_inf: Storage without infiltration (e.g., lined ponds)
    - supply_standard: Storage with infiltration
    """
    # Determine CSV path based on scenario
    if scenario_num == 0:
        csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_baseline_correct.csv"
        # If baseline_correct doesn't exist, create it from scenario_1_correct as template with all zeros
        import os
        if not os.path.exists(csv_path):
            csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_scenario_1_correct.csv"
    else:
        csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_scenario_{scenario_num}_correct.csv"

    intervention_data = get_intervention_data_from_csv(csv_path, "supply")

    surface_areas = {}
    added_recharges = {}
    added_recharge_capacity = 0  # Only Injection_Wells + Infiltration_Pond
    sw_storage_vol = 0
    sw_storage_recharge = 0

    for intervention, param_values in intervention_data.items():
        vol = supply_interventions.get(f"{intervention}_Vol", 0)
        category = get_intervention_category(intervention, "supply", list(param_values.keys()))
        params = get_parameters_for_intervention(intervention, param_values)

        # Get number of units using the registry to handle Nos vs Units naming (for Injection Wells only)
        units_var_name = get_variable_name("supply", intervention, "Units")
        units = supply_interventions.get(units_var_name, 0)

        # Map intervention names to legacy keys for backward compatibility
        key_mapping = {
            "Farm_Pond": "farm",
            "Farm_Pond_Lined": "farm_lined",
            "Check_Dam": "check_dam",
            "Infiltration_Pond": "inf_pond"
        }
        key = key_mapping.get(intervention, intervention.lower())

        # Handle based on category
        if category == "supply_no_depth_no_inf":
            # Direct injection (e.g., Injection_Wells) - multiply by Nos
            # Goes directly to groundwater recharge capacity
            added_recharge_capacity += to_float(vol, 0) * to_float(units, 0) * 30

        elif "Depth" in params:
            # Surface structures with depth (ponds, dams, etc.)
            # NOTE: Original code does NOT multiply by units for water balance calculations
            # Units are only used for economics display (calculated as Time_Period / Life_Span)
            depth = supply_interventions.get(f"{intervention}_Depth", 0)
            surface_area = calc_surface_area(vol, depth)

            surface_areas[key] = surface_area

            # Check if has infiltration rate
            if "Inf_Rate" in params:
                inf_rate = supply_interventions.get(f"{intervention}_Inf_Rate", 0)
                recharge = calc_added_monthly_recharge(surface_area, inf_rate)
                added_recharges[key] = recharge

                # Only Infiltration_Pond goes to added_recharge_capacity
                # Farm_Pond, Farm_Pond_Lined, Check_Dam go to SW storage
                if intervention == "Infiltration_Pond":
                    added_recharge_capacity += recharge
                else:
                    sw_storage_vol += to_float(vol, 0)
                    sw_storage_recharge += recharge
            else:
                # No infiltration (e.g., lined pond) - pure storage
                added_recharges[key] = 0
                sw_storage_vol += to_float(vol, 0)

    # Ensure legacy keys exist for backward compatibility with water_balance_coordinator
    legacy_keys = ["farm", "farm_lined", "check_dam", "inf_pond"]
    for key in legacy_keys:
        if key not in surface_areas:
            surface_areas[key] = 0
        if key not in added_recharges:
            added_recharges[key] = 0

    # SW storage capacity created (storage volume minus what percolates)
    sw_storage_capacity_created = sw_storage_vol - sw_storage_recharge

    return surface_areas, added_recharges, added_recharge_capacity, sw_storage_capacity_created


# recharge_capacity.py - Function 002: Calculates surface area from volume and depth
# Interactions: shared.utilities.to_float
def calc_surface_area(vol, depth):
    vol = to_float(vol, 0)
    depth = to_float(depth, 0)
    # Check if both vol and depth are 0
    if vol == 0 and depth == 0:
        return 0
    # Prevent division by zero
    if depth == 0:
        raise ValueError("Depth cannot be zero unless volume is also zero.")
    return vol / depth


# recharge_capacity.py - Function 003: Calculates added monthly recharge from surface area and infiltration rate
# Interactions: shared.utilities.to_float
def calc_added_monthly_recharge(surface_area, inf_rate):
    inf_rate = to_float(inf_rate, 0)
    return surface_area * inf_rate * 30 / 1000