# 9-Crop Intervention Implementation Plan

## Project Structure

### Directory Paths:
- **3-Crop System:** `/mnt/d/V4/drought_proofing_tool` (D:\V4\drought_proofing_tool)
  - Contains `Original/` folder - **DO NOT TOUCH**
- **9-Crop System:** `/mnt/d/V4/drought_proofing_tool_9cropsystem` (D:\V4\drought_proofing_tool_9cropsystem)
  - This is the active working directory for 9-crop implementation
- **Backups:**
  - `/mnt/d/V4/drought_proofing_tool_9cropsystem_1`
  - `/mnt/d/V4/drought_proofing_tool_9cropsystem_backup_20251013`
  - `/mnt/d/V4/drought_proofing_tool_original_3_crop`

## Current State Analysis

### **3-Crop Restructured System:**
- ✅ Uses `Crop_Area_1`, `Crop_Area_2`, `Crop_Area_3`
- ✅ Maps to: Kharif, Rabi, Summer
- ✅ Has dynamic intervention registry
- ✅ Example: `Crop_Area_1_Drip_Area = 500` (applies to Kharif crops)

### **9-Crop System Current State:**
- ⚠️ Still uses **3-crop intervention structure** (`Crop_Area_1/2/3`)
- ✅ Input file already has 9 crop slots: `Plot_1_Season_1` through `Plot_3_Season_3`
- ❌ **Mismatch:** Crops support 9 slots, interventions only support 3 slots

## The Problem

If a user wants to apply drip irrigation to:
- Plot 1, Season 2 (not Season 1) → **CANNOT** specify with current structure
- Different interventions per season → **CANNOT** specify with current structure

Current limitation: **Can only apply interventions at Plot level, not Plot+Season level**

## Selected Solution: Option A - Full 9-Crop Support

Expand to 9 intervention areas matching the 9 crop structure:

**Current (3-crop):**
```
Crop_Area_1_Drip_Area,500
Crop_Area_2_Drip_Area,0
Crop_Area_3_Drip_Area,0
```

**New (9-crop):**
```
Plot_1_Season_1_Drip_Area,500
Plot_1_Season_2_Drip_Area,0
Plot_1_Season_3_Drip_Area,0
Plot_2_Season_1_Drip_Area,300
Plot_2_Season_2_Drip_Area,0
Plot_2_Season_3_Drip_Area,0
Plot_3_Season_1_Drip_Area,0
Plot_3_Season_2_Drip_Area,0
Plot_3_Season_3_Drip_Area,0
```

**Pros:**
- ✅ Full flexibility - apply interventions to any season
- ✅ Consistent with 9-crop input structure
- ✅ Future-proof for complex cropping patterns

## Implementation Plan

### **Phase 1: Update Registry & Discovery** ⏳
1. ✅ **Update `intervention_registry.py`:**
   - Change param names from `Crop_Area_1/2/3` → 9 plot-season combinations
   - Add new param columns for areas 4-9

2. ⏳ **Update `intervention_discovery.py`:**
   - Adjust to read 9 columns instead of 3

### **Phase 2: Update CSV Files**
3. ⏳ **Create new intervention CSV templates:**
   - `interventions_baseline.csv` (migrate existing)
   - `interventions_scenario_1.csv` (migrate existing)
   - `interventions_scenario_2.csv` (migrate existing)
   - `interventions_scenario_3.csv` (migrate existing)

4. ⏳ **Migrate existing values:**
   - `Crop_Area_1` values → `Plot_1_Season_1`
   - `Crop_Area_2` values → `Plot_2_Season_1`
   - `Crop_Area_3` values → `Plot_3_Season_1`
   - All other season values = 0

### **Phase 3: Update Code References**
5. ⏳ **Update `input_utilities.py`:**
   - Change hardcoded `Kharif_Crop_*`, `Rabi_Crop_*`, `Summer_Crop_*` → `Plot_X_Season_Y_*`

6. ⏳ **Update `economics.py`:**
   - Adjust intervention loops to handle 9 areas

7. ⏳ **Update any other modules** that reference crop areas

### **Phase 4: Update Processing Logic**
8. ⏳ **Update crop processing modules:**
   - Ensure they aggregate 9-area interventions correctly
   - Map Plot_X_Season_Y back to actual crop calculations

### **Phase 5: Testing**
9. ⏳ **Test scenarios:**
   - Baseline (all zeros) should produce same results
   - Scenario 1 should produce equivalent results
   - Test new capability: apply intervention to Season 2

## File Changes Summary

| File | Change Type | Description | Status |
|------|-------------|-------------|--------|
| `intervention_registry.py` | Major | Add 6 more crop area params | ⏳ In Progress |
| `intervention_discovery.py` | Minor | Read 9 cols instead of 3 | ⏳ Pending |
| `interventions_*.csv` | Major | Expand from 3 to 9 crop areas | ⏳ Pending |
| `input_utilities.py` | Major | Replace all Kharif/Rabi/Summer refs | ⏳ Pending |
| `economics.py` | Minor | Loop over 9 areas | ⏳ Pending |
| `converter.py` | Minor | Handle 9 areas | ⏳ Pending |
| `crop_processing.py` | Minor | Map 9 areas to crops | ⏳ Pending |

## Naming Convention

### Supply Interventions (unchanged)
- No crop area parameters
- Example: `Farm_Pond_Vol`, `Check_Dam_Cost`

### Demand Interventions (changed)
**Before:** `Kharif_Crop_Drip_Area`, `Rabi_Crop_Drip_Area`, `Summer_Crop_Drip_Area`
**After:** `Plot_1_Season_1_Drip_Area`, `Plot_1_Season_2_Drip_Area`, ..., `Plot_3_Season_3_Drip_Area`

### Soil Interventions (changed)
**Before:** `Kharif_Crop_Mulching_Area`, `Rabi_Crop_Mulching_Area`, `Summer_Crop_Mulching_Area`
**After:** `Plot_1_Season_1_Mulching_Area`, `Plot_1_Season_2_Mulching_Area`, ..., `Plot_3_Season_3_Mulching_Area`

## Migration Strategy

For existing CSV files:
1. Read old format (`Crop_Area_1/2/3`)
2. Map to new format:
   - `Crop_Area_1` → `Plot_1_Season_1`
   - `Crop_Area_2` → `Plot_2_Season_1`
   - `Crop_Area_3` → `Plot_3_Season_1`
   - All other Plot_X_Season_Y = 0

## Testing Strategy

1. **Baseline Test:** Run with all interventions = 0, compare output with previous baseline
2. **Scenario 1 Test:** Migrate Scenario 1, compare output with previous Scenario 1
3. **New Feature Test:** Apply intervention to Season 2, verify it works correctly

## Notes

- **Backward Compatibility:** NOT maintained - will require CSV migration
- **Default Values:** All new season slots default to 0
- **Validation:** Ensure sum of areas doesn't exceed total crop area
