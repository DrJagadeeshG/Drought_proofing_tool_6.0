# Claude Context - Intervention Generalization Project

## Project Goal
Make the drought proofing tool fully dynamic for interventions - users can add new interventions by just editing CSV files without touching code.

## Key Principle
**Read existing hardcoded code → Understand logic → Write dynamic version → Verify matches original behavior**

## Current Architecture

### Intervention Categories (Based on Interventions_DPtool.xlsx)

**Supply Side:**
- `supply_standard`: Farm_Pond, Check_Dam, Infiltration_Pond (all params)
- `supply_no_inf`: Farm_Pond_Lined (no Inf_Rate)
- `supply_no_depth_no_inf`: Injection_Wells (no Depth, no Inf_Rate)

**Demand Side:**
- `demand_with_eff`: Drip_irrigation, Sprinkler_irrigation (has Eff)
- `demand_no_eff`: Land_Levelling, DSR, AWD, SRI, Ridge_Furrow, Deficit (no Eff)

**Soil Side:**
- `soil_cn_eva`: Cover_Crops, Mulching, Tillage (has Red_CN + Eva_Red)
- `soil_cn_only`: BBF, Bunds (has Red_CN only)
- `soil_eva_only`: Tank (has Eva_Red only)

### Files Created

1. **shared/intervention_registry.py**
   - Defines CSV structure, parameter schemas, intervention categories
   - Categorizes interventions by which parameters they use
   - NO hardcoded intervention names in logic

2. **shared/intervention_discovery.py**
   - Reads CSV files and discovers interventions dynamically
   - Returns intervention data based on categories

3. **converter.py** ✅ COMPLETED
   - Converts tabular CSV → key-value CSV
   - Fully dynamic using registry and categories
   - Only outputs parameters each intervention actually uses

## Completed Work

### Phase 1 - Part 1: ✅ DONE
- [x] Created intervention_registry.py with categories
- [x] Created intervention_discovery.py
- [x] Updated converter.py to use categories
- [x] Tested converter with scenario 1

## Remaining Work

### Phase 1 - Part 2: Update code to use registry
- [ ] **economics.py** - Replace hardcoded intervention lists (lines 41-42, 65-67, 100-101)
- [ ] **input_utilities.py** - Replace massive hardcoded dict (lines 491-523)

### Phase 2: Refactor function signatures
- [ ] **recharge_capacity.py** - Change: 14 params → 1 dict
- [ ] **main_controller.py** - Update calls to recharge_capacity

### Phase 3: Testing
- [ ] Test converter with all scenarios
- [ ] Test full system end-to-end

## Important Files to Read Before Editing

### For economics.py:
```
shared/economics.py (lines 39-124)
shared/intervention_registry.py
shared/intervention_discovery.py
```

### For input_utilities.py:
```
shared/input_utilities.py (lines 423-525, 530-640, 703-780)
shared/intervention_registry.py
```

### For recharge_capacity.py:
```
aquifer_storage_bucket/influx/recharge_capacity.py (entire file)
orchestrator/main_controller.py (lines 296-302)
```

## Workflow for Each File

1. **READ** the existing hardcoded implementation
2. **UNDERSTAND** what it does and how
3. **WRITE** the dynamic version using registry/discovery
4. **TEST** to ensure it matches original behavior
5. **UPDATE** todo list

## Key Registry Functions

```python
# Get interventions discovered from CSV
discover_interventions_from_csv(csv_path)  # Returns {supply: [...], demand: [...], soil: [...]}

# Get intervention category
get_intervention_category(intervention_name)  # Returns category like "supply_standard"

# Get parameters intervention actually uses
get_parameters_for_intervention(intervention_name)  # Returns list like ["Vol", "Depth", "Cost"...]

# Get variable name with proper naming
get_variable_name(int_type, intervention_name, parameter)  # Returns "Farm_Pond_Vol" etc.
```

## Naming Exceptions (handled in registry)

- `Injection_Wells` uses `Nos` instead of `Units`
- `Eff` parameter: `Eff_Drip_irrigation` (param first)
- `Red_CN`/`Eva_Red`: `Red_CN_Cover_Crops` (param first)
- Demand economic: `Drip_Irr_Cost` not `Drip_irrigation_Cost`
- Soil Bunds: `Red_CN_Bund` not `Red_CN_Bunds`
- Tank: `Tank_Desilting_Cost` for economics

## Success Criteria

✅ Add new intervention = just add row to CSV
✅ No code changes needed
✅ All tests pass
✅ Output matches original system exactly