# Data Pipeline and Analysis Flow

This document outlines the data processing steps from raw data preparation to final statistical outputs.

## Step 1: Cleaning and Organizing the Data (`python_analysis.ipynb`)

**What we did:** We took the initial raw data and tidied it up. 

**What's happening:** Raw data often has extra information we don't need, so we stripped out the unwanted columns. More importantly, we looked at the dates in the data and generated two new specific columns: `year_week` and `year_month`. This acts like sorting the data into weekly and monthly buckets. 

**The Result:** We saved this nicely organized, bucketed data into a new file called `Final Data.csv` so it's ready for the statistical analysis.

## Step 1.5: Filtering Specific Roles and Removing Sundays (`python_analysis33.ipynb`)

**What we did:** We created a new process focused on roles 'T1', 'T2', and 'T3' and filtering out Sundays.

**What's happening:** We used `Daily Retailer-check-in_v.4_Apr'26.xlsx` as the primary data source. This script filters by the `Role Name2` column, creates a `Role Type` column, and crucially excludes all Sunday check-ins before calculating monthly metrics (total visits, unique visits, and visit ratio). 

**The Result:** The cleaned and aggregated data is outputted to a new file named `Final Data11.csv` for focused analysis.

## Step 2: Crunching the Numbers (`statistical_analysis_v2.ipynb`)

**What we did:** We fed that clean `Final Data.csv` into our statistical analysis notebook.

**What's happening:** This notebook does all the mathematical heavy lifting. It calculates trends, aggregates the data based on those weekly and monthly buckets we created earlier, and runs statistical models. 

**The Result:** Because this process is complex, it outputs 4 files to keep things organized:

*   **The "Final Output" files (`Statistical_LLM_Input.csv` & `Statistical_LLM_Input_Monthly.csv`):** These are the polished, final results. They are formatted specifically so that an AI (Large Language Model) or downstream processes can read them easily to answer questions or generate reports.
*   **The "Debug" files (`Statistical_Debug_Data.csv` & `Statistical_Debug_Data_Monthly.csv`):** These contain background calculations and extra details. They exist just in case a developer needs to look under the hood and verify the math.

## Step 3: Advanced Trend Classification (`statistical_analysis_v3.ipynb`)

**What we did:** We introduced an advanced analytical layer focusing on multi-week trends and performance tagging.

**What's happening:** This notebook takes the prepared data and computes national weekly benchmarks (Mean and Sigma) for visits, unique visits, and visit ratio. It then uses Z-Scores to tag each TBM's performance (e.g., Top Performer, Average, Low Performer). Finally, it evaluates the sequence of these tags over a rolling 4-week window to assign a final business classification (e.g., Improving, Declining, Stable, Consistently Top). It also runs a parallel analysis that excludes the Visit Ratio metric entirely.

**The Result:** It outputs highly synthesized datasets tailored for AI context and high-level reporting:
*   **`Statistical_LLM_Input_v3.csv`:** The comprehensive 4-week trend analysis and classification dataset.
*   **`Statistical_LLM_Input_v3_Tags_Only.csv`:** A streamlined version containing only qualitative tags and classifications, removing raw numerical counts.
*   **`Statistical_LLM_Input_v3_No_Ratio.csv`:** A parallel analysis focusing purely on Volume and Reach, completely excluding the Visit Ratio metric.
*   **`Statistical_Debug_Data_v3.csv`:** The background reference sheet containing national benchmark averages and sigma boundaries.