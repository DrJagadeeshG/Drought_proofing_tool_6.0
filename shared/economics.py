"""
Economic calculations for drought proofing tool

This module contains functions for economic analysis:
- Intervention cost calculations
- Economic life and maintenance costs
- Net Present Value calculations

@author: Dr. Jagadeesh, Consultant, IWMI
"""

# ========================================
# FILE PURPOSE: Calculates economic analysis for drought proofing interventions including costs, NPV, and maintenance calculations
# ========================================

import pandas as pd
import numpy as np
from shared.utilities import to_float
from orchestrator.input_collector import collect_int_variables
from shared.intervention_discovery import discover_interventions_from_csv
from shared.intervention_registry import DEMAND_AREA_SUFFIXES, SOIL_AREA_SUFFIXES, get_variable_name


# economics.py - Function 001: Calculates the number of intervention units needed based on economic life and lifespan
# Interactions: numpy
def calculate_number_of_units(current_economic_life, inp_life_spans):
    inp_life_spans = np.where(inp_life_spans == 0, np.nan, inp_life_spans)

    num_units = np.where(
        current_economic_life - np.array(inp_life_spans) <= 0,
        1,
        np.ceil(current_economic_life / np.array(inp_life_spans))
    )
    num_units = np.where(np.isnan(num_units) | np.isinf(num_units), 0, num_units)

    return num_units.astype(int).tolist()


# economics.py - Function 002: Collects and structures supply-side intervention data including costs and specifications
# Interactions: orchestrator.input_collector.collect_int_variables, shared.utilities.to_float, calculate_number_of_units
def get_supplyside_int_data(economic_list,inp_source,master_path, scenario_num=0):
    user_input_vars = collect_int_variables(inp_source,master_path, scenario_num)

    # Discover interventions dynamically from CSV
    import os
    if scenario_num == 0:
        csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_baseline_correct.csv"
        if not os.path.exists(csv_path):
            csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_scenario_1_correct.csv"
    else:
        csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_scenario_{scenario_num}_correct.csv"

    interventions = discover_interventions_from_csv(csv_path)["supply"]

    supply_side_int = {
        "Intervention": [intervention.replace("_", " ") for intervention in interventions],
        "Volume (Cu.m)/Area": [to_float(user_input_vars.get(f"{intervention}_Vol", 0)) for intervention in interventions],
        "Depth (m)": [to_float(user_input_vars.get(f"{intervention}_Depth", 0)) for intervention in interventions],
        "Infiltration Rate (mm/day)": [to_float(user_input_vars.get(f"{intervention}_Inf_Rate", 0)) for intervention in interventions],
        "Cost (Rs/Cu.m)": [to_float(user_input_vars.get(f"{intervention}_Cost", 0)) for intervention in interventions],
        "Life Span (years)": [to_float(user_input_vars.get(f"{intervention}_Life_Span", 0)) for intervention in interventions],
        "Maintenance (%)": [to_float(user_input_vars.get(f"{intervention}_Maintenance", 0)) for intervention in interventions],
        }

    life_spans = np.array(supply_side_int["Life Span (years)"])
    current_economic_life = economic_list[1]
    supply_side_int["Number of Units"] = calculate_number_of_units(current_economic_life, life_spans)

    return supply_side_int


# economics.py - Function 003: Collects and structures demand-side intervention data from crop calendar areas
# Interactions: orchestrator.input_collector.collect_int_variables, shared.utilities.to_float, calculate_number_of_units
def get_demandside_int_data(df_cc, economic_list,inp_source,master_path, scenario_num=0):
    user_input_vars = collect_int_variables(inp_source,master_path, scenario_num)

    # Discover interventions dynamically from CSV
    import os
    if scenario_num == 0:
        csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_baseline_correct.csv"
        if not os.path.exists(csv_path):
            csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_scenario_1_correct.csv"
    else:
        csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_scenario_{scenario_num}_correct.csv"

    interventions = discover_interventions_from_csv(csv_path)["demand"]

    # Build volume list dynamically using area suffix mapping
    demand_volume = []
    for intervention in interventions:
        area_col = DEMAND_AREA_SUFFIXES.get(intervention, f"{intervention}_Area")
        demand_volume.append(df_cc[area_col].sum())

    # Build economic variable names dynamically
    econ_vars = []
    for intervention in interventions:
        # Use registry to get proper variable names
        cost_var = get_variable_name("demand", intervention, "Cost")
        life_var = get_variable_name("demand", intervention, "Life_Span")
        maint_var = get_variable_name("demand", intervention, "Maintenance")
        econ_vars.append((cost_var, life_var, maint_var))

    demand_side_int = {
        "Intervention": [intervention.replace("_", " ") for intervention in interventions],
        "Volume (Cu.m)/Area": demand_volume,
        "Depth (m)": [0] * len(interventions),
        "Infiltration Rate (mm/day)": [0] * len(interventions),
        "Cost (Rs/Cu.m)": [to_float(user_input_vars.get(cost_var, 0)) for cost_var, _, _ in econ_vars],
        "Life Span (years)": [to_float(user_input_vars.get(life_var, 0)) for _, life_var, _ in econ_vars],
        "Maintenance (%)": [to_float(user_input_vars.get(maint_var, 0)) for _, _, maint_var in econ_vars],
    }

    life_spans = np.array(demand_side_int["Life Span (years)"])
    current_economic_life = economic_list[1]
    demand_side_int["Number of Units"] = calculate_number_of_units(current_economic_life, life_spans)
    return demand_side_int


# economics.py - Function 004: Collects and structures soil moisture intervention data from crop calendar areas
# Interactions: orchestrator.input_collector.collect_int_variables, shared.utilities.to_float, calculate_number_of_units
def get_soil_moistureside_int_data(df_cc, economic_list,inp_source,master_path, scenario_num=0):
    user_input_vars = collect_int_variables(inp_source,master_path, scenario_num)

    # Discover interventions dynamically from CSV
    import os
    if scenario_num == 0:
        csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_baseline_correct.csv"
        if not os.path.exists(csv_path):
            csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_scenario_1_correct.csv"
    else:
        csv_path = f"{master_path}/Datasets/Inputs/csv_inputs/interventions_scenario_{scenario_num}_correct.csv"

    interventions = discover_interventions_from_csv(csv_path)["soil"]

    # Build volume list dynamically using area suffix mapping
    soil_moisture_volume = []
    for intervention in interventions:
        area_col = SOIL_AREA_SUFFIXES.get(intervention, f"{intervention}_Area")
        soil_moisture_volume.append(df_cc[area_col].sum())

    # Build economic variable names dynamically
    econ_vars = []
    for intervention in interventions:
        # Use registry to get proper variable names
        cost_var = get_variable_name("soil", intervention, "Cost")
        life_var = get_variable_name("soil", intervention, "Life_Span")
        maint_var = get_variable_name("soil", intervention, "Maintenance")
        econ_vars.append((cost_var, life_var, maint_var))

    soil_moisture_int = {
        "Intervention": [intervention.replace("_", " ") for intervention in interventions],
        "Volume (Cu.m)/Area": soil_moisture_volume,
        "Depth (m)": [0] * len(interventions),
        "Infiltration Rate (mm/day)": [0] * len(interventions),
        "Cost (Rs/Cu.m)": [to_float(user_input_vars.get(cost_var, 0)) for cost_var, _, _ in econ_vars],
        "Life Span (years)": [to_float(user_input_vars.get(life_var, 0)) for _, life_var, _ in econ_vars],
        "Maintenance (%)": [to_float(user_input_vars.get(maint_var, 0)) for _, _, maint_var in econ_vars],
    }

    life_spans = np.array(soil_moisture_int["Life Span (years)"])
    current_economic_life = economic_list[1]
    soil_moisture_int["Number of Units"] = calculate_number_of_units(current_economic_life, life_spans)
    return soil_moisture_int


# economics.py - Function 005: Combines supply-side, demand-side, and soil moisture intervention data into unified dataset
# Interactions: None
def create_intervention_data(supply_side_int, demand_side_int, soil_moisture_int):
    # Combine supply-side, demand-side, and soil moisture interventions
    combined_data = {
        key: supply_side_int[key] + demand_side_int[key] + soil_moisture_int[key]
        for key in supply_side_int.keys()
    }
    return combined_data


# economics.py - Function 006: Calculates total cost by multiplying volume and unit cost
# Interactions: None
def calc_cost(v, c):
    return v * c


# economics.py - Function 007: Calculates Equalized Annual Cost using capital recovery factor
# Interactions: None
def calculate_eac(total_capital_cost, interest_rate, time_period):
    # Check for zero values that might cause division by zero
    if interest_rate == 0:
        raise ValueError("Interest rate cannot be 0 to avoid division by zero.")
    if time_period == 0:
        raise ValueError("Time period cannot be 0 to avoid division by zero.")
    return (total_capital_cost * (interest_rate / 100)) / (1 - (1 + (interest_rate / 100)) ** (-time_period))


# economics.py - Function 008: Calculates annual maintenance costs based on percentage of equalized annual cost
# Interactions: pandas
def calculate_maintenance_cost(df, time_period):
    # Ensure "Equalized Annual Cost" and "Maintenance (%)" columns exist in the DataFrame
    if "Equalized Annual Cost" not in df.columns or "Maintenance (%)" not in df.columns:
        raise ValueError("DataFrame must contain 'Equalized Annual Cost' and 'Maintenance (%)' columns")
    # Calculate Maintenance Cost
    df["Maintenance Cost"] = df["Equalized Annual Cost"] * (df["Maintenance (%)"] / 100) * time_period
    return df


# economics.py - Function 009: Calculates Net Present Value of intervention costs over project lifetime
# Interactions: None
def calc_npv(maintenance_cost, equalized_annual_cost, interest_rate, time_period):
    return maintenance_cost + (1 - (1 / ((1 + (interest_rate / 100)) ** time_period))) * (
                equalized_annual_cost / (interest_rate / 100))


# economics.py - Function 010: Calculates economic parameters for interventions
# Interactions: calc_cost, calculate_eac, calculate_maintenance_cost, calc_npv, pandas, numpy
def calc_int_economics(combined_intervention_data, economic_list):
    df_int = pd.DataFrame(combined_intervention_data)

    # Replace empty lists with NaN for cleaner data using map instead of applymap
    df_int = df_int.map(lambda x: np.nan if isinstance(x, list) and len(x) == 0 else x)

    df_int["Capital Cost"] = df_int.apply(
        lambda row: calc_cost(row["Volume (Cu.m)/Area"], row["Cost (Rs/Cu.m)"]),
        axis=1
    )
    df_int["Total Capital Cost"] = df_int.apply(
        lambda row: calc_cost(row["Capital Cost"], row["Number of Units"]),
        axis=1)

    df_int["Equalized Annual Cost"] = df_int.apply(
        lambda row: calculate_eac(row["Total Capital Cost"], economic_list[0], economic_list[1]),
        axis=1
    )

    df_int = calculate_maintenance_cost(df_int, economic_list[1])

    df_int["NPV"] = df_int.apply(
        lambda row: calc_npv(row["Maintenance Cost"], row["Equalized Annual Cost"], economic_list[0], economic_list[1]),
        axis=1
    )
    return df_int


# economics.py - Function 011: Calculates comprehensive intervention economics
# Interactions: get_supplyside_int_data, get_demandside_int_data, get_soil_moistureside_int_data, create_intervention_data, calc_int_economics
def calculate_intervention_economics(economic_list, df_cc,inp_source,master_path, scenario_num=0):
    print("FUNCTION 21: calculate_intervention_economics() - Calculating intervention economics")
    supply_side_int = get_supplyside_int_data(economic_list,inp_source,master_path, scenario_num)
    demand_side_int = get_demandside_int_data(df_cc, economic_list,inp_source,master_path, scenario_num)
    soil_moisture_int = get_soil_moistureside_int_data(df_cc, economic_list,inp_source,master_path, scenario_num)
    combined_intervention_data = create_intervention_data(supply_side_int, demand_side_int, soil_moisture_int)
    df_int = calc_int_economics(combined_intervention_data, economic_list)
    return df_int



