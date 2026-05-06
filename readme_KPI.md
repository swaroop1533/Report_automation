# KPI Implementation Summary & Documentation

This document summarizes the data processing, merging logic, and KPI calculations implemented for the TBM performance analysis. It serves as the foundation for the next phase of the project: generating Improvement, Appreciable, and Actionable Insights.

---

## 📂 1. Files & Artifacts

### Input Files
*   **`Daily Retailer-check-in_v.4_Apr'26.xlsx`**: Used to extract Master Data (Hierarchy, Role Types, and Retailer Types).
*   **`AllRecords_retailer-check-in (20).xlsx`**: The raw daily check-in logs containing individual TBM visits.
*   **`.env`**: Contains the `MONGODB_URI` used to connect to the database.

### Scripts & Notebooks Created
1.  **`python_analysis_master.ipynb`**: Extracts and deduplicates the master hierarchy.
2.  **`insert_min_count.py`**: Setup script to insert the `workday_min_visits` threshold (default `2`) into MongoDB.
3.  **`python_analysis_KPI.ipynb`**: Calculates the 4 KPIs aggregated at a **Global** organizational level per month.
4.  **`python_analysis_KPI_ZBM.ipynb`**: Calculates the 4 KPIs aggregated at the **ZBM** level per month.

### Output Files Generated
*   **`Master_1_Roles.csv`**: Clean hierarchy with T1/T2/T3 roles.
*   **`Master_2_Retailers.csv`**: Clean hierarchy mapped to COR and DID Retailer statuses.
*   **`Daily_TBM_Visits.csv` / `Daily_TBM_Visits_ZBM_Context.csv`**: Intermediate tables containing strictly the daily counts (`total_visits`, `unique_visits`, `visit ratio`) per TBM per day.
*   **`Global_Monthly_KPIs.csv`**: The final 4 KPIs as a single row per month for the whole organization.
*   **`ZBM_Monthly_KPIs.csv`**: The final 4 KPIs calculated independently for each ZBM per month.

---

## 🛠️ 2. Data Preparation & Merging Logic

A significant challenge in the data was **Case Mismatches** and **Trailing Spaces** between the different Excel files (e.g., "Rajesh Pawar" vs "RAJESH PAWAR"). 

**The Merging Strategy:**
1.  **Strict Deduplication**: When creating the Master tables, we used `drop_duplicates(subset=[...hierarchy...])` to ensure exactly ONE row exists per TBM, preventing data explosion.
2.  **Date Parsing & Filtering**:
    *   Filtered out any check-in that wasn't for the `TBM` role.
    *   Dropped all rows where the `Date` fell on a Sunday.
    *   Converted remaining dates to a `Year_Month` format (e.g., `2026-04`).
3.  **Robust Key Generation**: Before merging the check-in data with the Master data, the code creates temporary merge keys for the hierarchy columns (`Area`, `ABM`, `Zone`, `ZBM`, `Territory`, `TBM`). It forces these columns to be **UPPERCASE** and strips any surrounding spaces (`.astype(str).str.strip().str.upper()`).
4.  **Data Cleaning**: After an `inner` merge on the Master tables, we performed a `left` merge on the check-in data using the robust keys. Any check-ins that still failed to match a Master record (resulting in NaN roles) were dropped to ensure data integrity.

---

## 📊 3. The 4 KPIs & Calculation Logic

Both the Global and ZBM notebooks follow a 2-Step process:
*   **Step A (Daily Rollup)**: Groups the raw check-ins by TBM and exact `Date` to get `total_visits`, `unique_visits`, and `visit ratio`.
*   **Step B (Monthly Aggregation)**: Groups the daily data by `Year_Month` (and ZBM hierarchy for the ZBM notebook) to calculate the final 4 KPIs.

### The Calculations:

#### 1. Average Visits per TBM per Day
*   **Logic**: `(Total Visits in the month) / (Number of Unique TBMs reporting) / (Total Elapsed Workdays in the month)`
*   *Elapsed Workdays* is determined dynamically by counting the number of unique, non-Sunday dates present in the dataset for that specific month/ZBM.

#### 2. COR Retailer Visits Ratio
*   **Logic**: `(Sum of visits where COR Retailer == 'COR Ret') / (Total Visits)`
*   Flags string variations robustly (e.g., "COR RETAILER", "COR").

#### 3. Distributor (DID) Retailer Visits Ratio
*   **Logic**: `(Sum of visits where DID Retailer == 'Dist Ret') / (Total Visits)`

#### 4. Workday Completion (Count & %)
This is the most complex KPI and relies on MongoDB for dynamic configuration.
1.  **MongoDB Fetch**: The notebook queries the `chatbot.Min_Count` collection to get `workday_min_visits` (currently set to **2**).
2.  **Daily Check**: For every TBM, on every day they worked, it checks: `Did total_visits >= min_count?` If yes, the day is marked as completed (`True`).
3.  **Adherence Check**: It sums up the completed days for a TBM in the month. It then calculates the required threshold: `0.8 * elapsed_workdays`. If the TBM's completed days >= required days, that TBM is considered **Adherent**.
4.  **The Columns**: 
    *   **`Workday Completion (#TBMs Adherent)`**: The raw count of individual TBMs who met the threshold.
    *   **`Workday Completion %`**: `(Adherent TBMs / Total Unique TBMs) * 100`

---

## 🚀 4. Ready for Next Steps (Insights Generation)

With these metrics successfully calculated and outputted to `ZBM_Monthly_KPIs.csv`, the data is perfectly staged for the next requirement:
1.  **Improvement Insights** (Highlighting repetitive visits, declining visits, and backlog).
2.  **Appreciable Insights** (Highlighting consistent workday adherence and unique retailer visits).
3.  **Actionable Insights** (Correlating KPIs).
4.  **Visit Maps generation**.
