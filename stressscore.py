import pandas as pd
import numpy as np
import mysql.connector
from sqlalchemy import create_engine
from scipy import stats
import matplotlib.pyplot as plt

df = pd.read_csv("student_smartphone_usage_with_names_10000.csv")

print("✅ Dataset Loaded Successfully!")
print("Shape:", df.shape)
print("\nPreview:")
print(df.head())

print("\nMissing Values per Column:")
print(df.isnull().sum())

df.fillna(df.mean(numeric_only=True), inplace=True)

numeric_cols = [
    "X1_DailySmartphoneUsage(hrs/day)",
    "X2_ScreenTimeBeforeSleep(hrs)",
    "X3_AvgSleepDuration(hrs/night)",
    "X4_SocialMediaAppsUsed",
    "X5_LateNightPhoneUse(nights/week)",
    "X6_StudyInterruptions(perDay)",
    "X7_GPA(0-10)",
    "X8_PhysicalActivity(hrs/week)",
    "X9_GamingDuration(hrs/day)",
    "X10_AcademicWorkload(hrs/day)"
]

df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors="coerce")

print("\nData Types After Cleaning:")
print(df.dtypes)

df["StressScore(1-10)"] = (
    3
    + 0.3 * df["X1_DailySmartphoneUsage(hrs/day)"]
    + 0.4 * df["X2_ScreenTimeBeforeSleep(hrs)"]
    - 0.25 * df["X3_AvgSleepDuration(hrs/night)"]
    + 0.25 * df["X5_LateNightPhoneUse(nights/week)"]
    + 0.3 * df["X6_StudyInterruptions(perDay)"]
    - 0.2 * df["X8_PhysicalActivity(hrs/week)"]
    + np.random.normal(0, 1, len(df))  
)


df["StressScore(1-10)"] = np.clip(df["StressScore(1-10)"], 1, 10)

output_path = "cleaned_student_data_with_stress.csv"
try:
    df.to_csv(output_path, index=False)
    print("\n✅ Stress Score Added & Data Cleaned Successfully!")
    print(f"Saved as: {output_path}")
except PermissionError as e:
    import datetime
    temp_path = f"cleaned_student_data_with_stress_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(temp_path, index=False)
    print(f"\n❌ Permission denied when saving to {output_path}. Error: {e}")
    print("The file may be open in another program. Saved to a new file instead.")
    print(f"Saved as: {temp_path}")
    output_path = temp_path  

print("\nSummary Statistics:")
print(df.describe())
username = "root"          
password = "123456"
host = "localhost"         
database = "studentstress_db"    

engine = create_engine(f"mysql+mysqlconnector://{username}:{password}@{host}/{database}")

df.to_sql("student_stress_data", con=engine, if_exists="replace", index=False)

print("✅ Data successfully stored in MySQL database!")
print(f"Database: {database}, Table: student_stress_data")


print("\n🔍 Performing Statistical Tests...")


high_gpa = df[df["X7_GPA(0-10)"] > 7]["StressScore(1-10)"]
low_gpa = df[df["X7_GPA(0-10)"] <= 7]["StressScore(1-10)"]
t_stat, p_value = stats.ttest_ind(high_gpa, low_gpa)
print(f"\nT-test (High GPA >7 vs Low GPA <=7): t-statistic = {t_stat:.3f}, p-value = {p_value:.3f}")
if p_value < 0.05:
    print("Significant difference in stress scores between GPA groups.")
else:
    print("No significant difference in stress scores between GPA groups.")


groups = [df[df["X4_SocialMediaAppsUsed"] == i]["StressScore(1-10)"] for i in df["X4_SocialMediaAppsUsed"].unique() if len(df[df["X4_SocialMediaAppsUsed"] == i]) > 1]
if len(groups) > 1:
    f_stat, p_value_anova = stats.f_oneway(*groups)
    print(f"\nANOVA (Stress scores by number of social media apps): F-statistic = {f_stat:.3f}, p-value = {p_value_anova:.3f}")
    if p_value_anova < 0.05:
        print("Significant differences in stress scores across social media app groups.")
    else:
        print("No significant differences in stress scores across social media app groups.")
else:
    print("\nNot enough groups for ANOVA on social media apps.")

print("\n✅ Statistical Analysis Complete!")


print("Data is ready for Power BI: Use 'cleaned_student_data_with_stress.csv' to create interactive dashboards.")
