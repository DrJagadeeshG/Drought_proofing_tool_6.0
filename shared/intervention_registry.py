"""
Intervention Registry
=====================

Defines CSV structure, parameter schemas, and intervention categories.
Intervention names are discovered dynamically from CSV files.

Based on Interventions_DPtool.xlsx specification.

@author: Drought Proofing Tool Team
"""

# =============================================================================
# CSV STRUCTURE
# =============================================================================

SECTION_ROW = 4
HEADER_ROW = 5
DATA_START_ROW = 6


# =============================================================================
# INTERVENTION TYPE CONFIGURATIONS
# =============================================================================

INTERVENTION_TYPES = {
    "supply": {
        "name_col": 0,
        "param_cols": {
            "Vol": 1,
            "Depth": 2,
            "Inf_Rate": 3,
            "Cost": 4,
            "Life_Span": 5,
            "Maintenance": 6,
            "Units": 7
        }
    },
    "demand": {
        "name_col": 9,
        "param_cols": {
            "Plot_1_Season_1": 10,
            "Plot_1_Season_2": 11,
            "Plot_1_Season_3": 12,
            "Plot_2_Season_1": 13,
            "Plot_2_Season_2": 14,
            "Plot_2_Season_3": 15,
            "Plot_3_Season_1": 16,
            "Plot_3_Season_2": 17,
            "Plot_3_Season_3": 18,
            "Eff": 19,
            "Cost": 20,
            "Life_Span": 21,
            "Maintenance": 22
        }
    },
    "soil": {
        "name_col": 24,
        "param_cols": {
            "Plot_1_Season_1": 25,
            "Plot_1_Season_2": 26,
            "Plot_1_Season_3": 27,
            "Plot_2_Season_1": 28,
            "Plot_2_Season_2": 29,
            "Plot_2_Season_3": 30,
            "Plot_3_Season_1": 31,
            "Plot_3_Season_2": 32,
            "Plot_3_Season_3": 33,
            "Red_CN": 34,
            "Eva_Red": 35,
            "Cost": 36,
            "Life_Span": 37,
            "Maintenance": 38
        }
    }
}


# =============================================================================
# INTERVENTION CATEGORIES (which params each intervention uses)
# =============================================================================

INTERVENTION_CATEGORIES = {
    # Supply categories
    "supply_standard": {
        "known_interventions": ["Farm_Pond", "Check_Dam", "Infiltration_Pond", "Farm_Pond_Lined"],
        "params": ["Vol", "Depth", "Inf_Rate", "Cost", "Life_Span", "Maintenance", "Units"]
    },
    "supply_no_depth_no_inf": {
        "known_interventions": ["Injection_Wells"],
        "params": ["Vol", "Cost", "Life_Span", "Maintenance", "Units"]
    },

    # Demand categories
    "demand_with_eff": {
        "known_interventions": ["Drip_irrigation", "Sprinkler_irrigation"],
        "params": ["Plot_1_Season_1", "Plot_1_Season_2", "Plot_1_Season_3", "Plot_2_Season_1", "Plot_2_Season_2", "Plot_2_Season_3", "Plot_3_Season_1", "Plot_3_Season_2", "Plot_3_Season_3", "Eff", "Cost", "Life_Span", "Maintenance"]
    },
    "demand_no_eff": {
        "known_interventions": ["Land_Levelling", "Direct_Seeded_Rice", "Alternate_Wetting_And_Dry",
                         "SRI", "Ridge_Furrow_Irrigation", "Deficit_Irrigation"],
        "params": ["Plot_1_Season_1", "Plot_1_Season_2", "Plot_1_Season_3", "Plot_2_Season_1", "Plot_2_Season_2", "Plot_2_Season_3", "Plot_3_Season_1", "Plot_3_Season_2", "Plot_3_Season_3", "Cost", "Life_Span", "Maintenance"]
    },

    # Soil categories
    "soil_cn_eva": {
        "known_interventions": ["Cover_Crops", "Mulching", "Tillage"],
        "params": ["Plot_1_Season_1", "Plot_1_Season_2", "Plot_1_Season_3", "Plot_2_Season_1", "Plot_2_Season_2", "Plot_2_Season_3", "Plot_3_Season_1", "Plot_3_Season_2", "Plot_3_Season_3", "Red_CN", "Eva_Red", "Cost", "Life_Span", "Maintenance"]
    },
    "soil_cn_only": {
        "known_interventions": ["BBF", "Bunds"],
        "params": ["Plot_1_Season_1", "Plot_1_Season_2", "Plot_1_Season_3", "Plot_2_Season_1", "Plot_2_Season_2", "Plot_2_Season_3", "Plot_3_Season_1", "Plot_3_Season_2", "Plot_3_Season_3", "Red_CN", "Cost", "Life_Span", "Maintenance"]
    },
    "soil_eva_only": {
        "known_interventions": ["Tank"],
        "params": ["Plot_1_Season_1", "Plot_1_Season_2", "Plot_1_Season_3", "Plot_2_Season_1", "Plot_2_Season_2", "Plot_2_Season_3", "Plot_3_Season_1", "Plot_3_Season_2", "Plot_3_Season_3", "Eva_Red", "Cost", "Life_Span", "Maintenance"]
    }
}


# =============================================================================
# NAMING EXCEPTIONS (only true exceptions we discovered)
# =============================================================================

# These are exceptions we found by comparing to converter.py and other code
VARIABLE_NAME_EXCEPTIONS = {
    # Supply: Injection_Wells uses "Nos" instead of "Units"
    ("supply", "Injection_Wells", "Units"): "Injection_Wells_Nos",

    # Demand: Economic naming uses different prefixes
    ("demand", "Drip_irrigation", "Cost"): "Drip_Irr_Cost",
    ("demand", "Drip_irrigation", "Life_Span"): "Drip_Irr_Life_Span",
    ("demand", "Drip_irrigation", "Maintenance"): "Drip_Irr_Maintenance",
    ("demand", "Sprinkler_irrigation", "Cost"): "Sprinkler_Irr_Cost",
    ("demand", "Sprinkler_irrigation", "Life_Span"): "Sprinkler_Irr_Life_Span",
    ("demand", "Sprinkler_irrigation", "Maintenance"): "Sprinkler_Irr_Maintenance",

    # Soil: Tank uses "Tank_Desilting" prefix for economics
    ("soil", "Tank", "Cost"): "Tank_Desilting_Cost",
    ("soil", "Tank", "Life_Span"): "Tank_Desilting_Life_Span",
    ("soil", "Tank", "Maintenance"): "Tank_Desilting_Maintenance",

    # Soil: Bunds uses "Bund" (singular) in some places
    ("soil", "Bunds", "Red_CN"): "Red_CN_Bund",
    ("soil", "Bunds", "Cost"): "Bund_Cost",
    ("soil", "Bunds", "Life_Span"): "Bund_Life_Span",
    ("soil", "Bunds", "Maintenance"): "Bund_Maintenance",
}

# Area suffix mapping for demand interventions (from converter.py)
DEMAND_AREA_SUFFIXES = {
    "Drip_irrigation": "Drip_Area",
    "Sprinkler_irrigation": "Sprinkler_Area",
    "Direct_Seeded_Rice": "DSR_Area",
    "Alternate_Wetting_And_Dry": "AWD_Area",
    "SRI": "SRI_Area",
    "Ridge_Furrow_Irrigation": "Ridge_Furrow_Area",
    "Deficit_Irrigation": "Deficit_Area",
    "Land_Levelling": "Land_Levelling_Area"
}

# Area suffix mapping for soil interventions
SOIL_AREA_SUFFIXES = {
    "Cover_Crops": "Cover_Area",
    "Mulching": "Mulching_Area",
    "BBF": "BBF_Area",
    "Bunds": "Bunds_Area",
    "Tillage": "Tillage_Area",
    "Tank": "Tank_Area"
}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_intervention_category(intervention_name, intervention_type=None, available_params=None):
    """
    Determine category for an intervention.

    Strategy:
    1. Check if it's a known intervention - use predefined category
    2. If unknown, infer category from available params

    Args:
        intervention_name: Name of intervention
        intervention_type: 'supply', 'demand', or 'soil' (optional, for optimization)
        available_params: List of params this intervention has (optional)
    """
    # Filter categories by intervention type if provided
    if intervention_type:
        categories_to_check = {k: v for k, v in INTERVENTION_CATEGORIES.items() if k.startswith(intervention_type)}
    else:
        categories_to_check = INTERVENTION_CATEGORIES

    # Step 1: Check if this is a known intervention
    for category, config in categories_to_check.items():
        if intervention_name in config.get("known_interventions", []):
            return category

    # Step 2: If unknown intervention, infer from available params
    if available_params:
        available_set = set(available_params)
        for category, config in categories_to_check.items():
            if set(config["params"]) == available_set:
                return category

    return None


def get_parameters_for_intervention(intervention_name, intervention_data=None):
    """
    Get list of parameters that an intervention actually uses.

    Args:
        intervention_name: Name of intervention
        intervention_data: Dict of param values from CSV (optional)
    """
    if intervention_data is None:
        # Fallback: return empty list (caller should provide intervention_data)
        return []

    # Determine which parameters have non-empty values
    # This tells us which parameters the intervention actually uses
    available_params = []
    for param, value in intervention_data.items():
        # Consider param "available" if it has a non-empty, non-zero value in CSV
        if value and str(value).strip() and str(value).strip() != "0":
            available_params.append(param)

    # But we need to return the FULL param list for the category, not just non-zero ones
    # So we need to infer the intervention type and find matching category
    # Determine intervention type based on which param columns this has
    all_params_in_data = list(intervention_data.keys())

    intervention_type = None
    if "Vol" in all_params_in_data:
        intervention_type = "supply"
    elif "Eff" in all_params_in_data or ("Crop_Area_1" in all_params_in_data and "Cost" in all_params_in_data):
        intervention_type = "demand"
    elif "Red_CN" in all_params_in_data or "Eva_Red" in all_params_in_data:
        intervention_type = "soil"

    if not intervention_type:
        return []

    # Find matching category based on which params are present (not their values)
    category = get_intervention_category(intervention_name, intervention_type, all_params_in_data)

    if category:
        return INTERVENTION_CATEGORIES[category]["params"]

    return []


def get_parameters(intervention_type):
    """Get list of ALL possible parameters for an intervention type."""
    return list(INTERVENTION_TYPES[intervention_type]["param_cols"].keys())


def get_variable_name(intervention_type, intervention_name, parameter):
    """
    Generate the variable name for an intervention parameter.
    Follows pattern: {intervention}_{parameter}
    Handles all known exceptions.
    """
    # Check exceptions first
    exception_key = (intervention_type, intervention_name, parameter)
    if exception_key in VARIABLE_NAME_EXCEPTIONS:
        return VARIABLE_NAME_EXCEPTIONS[exception_key]

    # Special handling for area parameters in demand/soil
    if parameter.startswith("Plot_"):
        # Extract plot and season from parameter like "Plot_1_Season_1"
        parts = parameter.split("_")
        plot_num = parts[1]  # Get 1, 2, or 3
        season_num = parts[3]  # Get 1, 2, or 3

        if intervention_type == "demand":
            area_suffix = DEMAND_AREA_SUFFIXES.get(intervention_name, f"{intervention_name}_Area")
        elif intervention_type == "soil":
            area_suffix = SOIL_AREA_SUFFIXES.get(intervention_name, f"{intervention_name}_Area")
        else:
            area_suffix = f"{intervention_name}_Area"

        return f"Plot_{plot_num}_Season_{season_num}_{area_suffix}"

    # Special handling for Eff (parameter comes first)
    if parameter == "Eff":
        return f"Eff_{intervention_name}"

    # Special handling for Red_CN and Eva_Red (parameter comes first)
    if parameter in ["Red_CN", "Eva_Red"]:
        return f"{parameter}_{intervention_name}"

    # Default pattern: {intervention}_{parameter}
    return f"{intervention_name}_{parameter}"