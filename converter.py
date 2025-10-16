"""
Intervention CSV Converter
==========================

This module converts tabular "correct" CSV files to key-value pair CSV files.

User Flow:
1. Users edit: interventions_scenario_X_correct.csv (tabular format)
2. This converter creates: interventions_scenario_X.csv (key-value format)
3. System uses: The generated key-value files

Usage:
    python converter.py [scenario_number]
    python converter.py all
"""

import pandas as pd
import os
import sys
from shared.intervention_registry import INTERVENTION_TYPES, DATA_START_ROW, get_variable_name, get_parameters, get_parameters_for_intervention
from shared.intervention_discovery import discover_interventions_from_csv, get_intervention_data_from_csv

def read_correct_csv(scenario_num):
    """Read the tabular 'correct' CSV file for a scenario."""
    file_path = f"Datasets/Inputs/csv_inputs/interventions_scenario_{scenario_num}_correct.csv"
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Correct CSV file not found: {file_path}")
    
    # Read the CSV file
    df = pd.read_csv(file_path, header=None)
    return df

def parse_tabular_data(df, csv_path):
    """Parse the tabular CSV data into structured format using registry and categories."""
    data = {}

    # Find the general settings
    for i, row in df.iterrows():
        if pd.notna(row[0]) and row[0] == 'Time_Period':
            data['Time_Period'] = row[1]
        elif pd.notna(row[0]) and row[0] == 'Interest_Rate':
            data['Interest_Rate'] = row[1]

    interventions = {}

    # Process each intervention type using registry
    for int_type in ['supply', 'demand', 'soil']:
        intervention_data = get_intervention_data_from_csv(csv_path, int_type)

        for intervention_name, param_values in intervention_data.items():
            # Get only the parameters this intervention actually uses (based on category)
            params_to_use = get_parameters_for_intervention(intervention_name, param_values)

            for param in params_to_use:
                var_name = get_variable_name(int_type, intervention_name, param)
                value = param_values.get(param, 0)
                interventions[var_name] = value if pd.notna(value) else 0

    # Add general settings
    interventions['Time_Period'] = data.get('Time_Period', 20)
    interventions['Interest_Rate'] = data.get('Interest_Rate', 7)

    return interventions

def generate_keyvalue_csv(interventions, scenario_num, csv_path):
    """Generate key-value pair CSV file from interventions data using registry and categories."""
    output_file = f"Datasets/Inputs/csv_inputs/interventions_scenario_{scenario_num}.csv"

    # Build parameter order dynamically from registry
    parameter_order = ['Time_Period', 'Interest_Rate']

    # Add all intervention variables in order: supply, demand, soil
    for int_type in ['supply', 'demand', 'soil']:
        intervention_data = get_intervention_data_from_csv(csv_path, int_type)

        for intervention_name, param_values in intervention_data.items():
            # Get only the parameters this intervention actually uses
            params_to_use = get_parameters_for_intervention(intervention_name, param_values)

            for param in params_to_use:
                var_name = get_variable_name(int_type, intervention_name, param)
                parameter_order.append(var_name)

    # Write to CSV file
    with open(output_file, 'w', newline='') as f:
        for param in parameter_order:
            value = interventions.get(param, 0)
            if pd.isna(value) or value == '' or value is None:
                value = 0
            f.write(f"{param},{value}\n")

    print(f"Generated: {output_file}")

def convert_scenario(scenario_num):
    """Convert a single scenario from tabular to key-value format."""
    try:
        print(f"Converting scenario {scenario_num}...")

        # Read the correct CSV file
        csv_path = f"Datasets/Inputs/csv_inputs/interventions_scenario_{scenario_num}_correct.csv"
        df = read_correct_csv(scenario_num)

        # Parse the tabular data
        interventions = parse_tabular_data(df, csv_path)

        # Generate key-value CSV
        generate_keyvalue_csv(interventions, scenario_num, csv_path)

        print(f"✅ Successfully converted scenario {scenario_num}")

    except Exception as e:
        print(f"❌ Error converting scenario {scenario_num}: {str(e)}")
        raise

def main():
    """Main function to handle command line arguments."""
    if len(sys.argv) < 2:
        print("Usage: python converter.py [scenario_number|all]")
        print("Examples:")
        print("  python converter.py 1")
        print("  python converter.py all")
        return
    
    arg = sys.argv[1].lower()
    
    if arg == 'all':
        # Convert all scenarios
        for scenario in [1, 2, 3]:
            try:
                convert_scenario(scenario)
            except Exception as e:
                print(f"Failed to convert scenario {scenario}: {e}")
    else:
        # Convert specific scenario
        try:
            scenario_num = int(arg)
            if scenario_num not in [1, 2, 3]:
                print("Error: Scenario number must be 1, 2, or 3")
                return
            convert_scenario(scenario_num)
        except ValueError:
            print("Error: Invalid scenario number")

if __name__ == "__main__":
    main()
