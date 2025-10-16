"""Reads CSV files and discovers interventions dynamically."""

import pandas as pd
import os
from shared.intervention_registry import (
    INTERVENTION_TYPES,
    DATA_START_ROW,
    get_variable_name,
    get_parameters
)


def discover_interventions_from_csv(csv_path):
    """Discover all interventions from CSV file."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path, header=None)
    interventions = {}

    for int_type, config in INTERVENTION_TYPES.items():
        interventions[int_type] = []
        name_col = config["name_col"]

        for i in range(DATA_START_ROW, len(df)):
            row = df.iloc[i]
            name = row[name_col]

            if pd.notna(name) and str(name).strip() != "":
                intervention_name = str(name).strip()
                interventions[int_type].append(intervention_name)
            else:
                break

    return interventions


def get_intervention_data_from_csv(csv_path, intervention_type):
    """Read all intervention data for a specific type from CSV."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path, header=None)
    config = INTERVENTION_TYPES[intervention_type]
    name_col = config["name_col"]
    param_cols = config["param_cols"]
    intervention_data = {}

    for i in range(DATA_START_ROW, len(df)):
        row = df.iloc[i]
        name = row[name_col]

        if pd.notna(name) and str(name).strip() != "":
            intervention_name = str(name).strip()
            params = {}

            for param_name, col_idx in param_cols.items():
                value = row[col_idx] if col_idx < len(row) else 0
                params[param_name] = value if pd.notna(value) else 0

            intervention_data[intervention_name] = params
        else:
            break

    return intervention_data


def get_all_variable_names(csv_path, intervention_type):
    """Get all variable names for an intervention type from CSV."""
    interventions = discover_interventions_from_csv(csv_path)[intervention_type]
    parameters = get_parameters(intervention_type)

    variables = []
    for intervention in interventions:
        for parameter in parameters:
            var_name = get_variable_name(intervention_type, intervention, parameter)
            variables.append(var_name)

    return variables


def get_variable_value(csv_path, intervention_type, intervention_name, parameter):
    """Get a specific variable value from CSV."""
    intervention_data = get_intervention_data_from_csv(csv_path, intervention_type)

    if intervention_name in intervention_data:
        return intervention_data[intervention_name].get(parameter, 0)

    return 0