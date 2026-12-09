
# ============================================================
# LOAD YOUR REAL MYM FRACTAL DATA INTO COLAB
# ============================================================
# Step 1: Upload your Excel file to Colab
#   - Click the folder icon (left sidebar)
#   - Click the upload icon (up arrow)
#   - Select your Excel file (e.g., "19. Asia_3-Jun_mym_1700-2100-(A).xlsx")
# Step 2: Run this cell
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Read the Excel file
# Replace the filename with your actual uploaded file name
file_name = "19. Asia_3-Jun_mym_1700-2100-(A).xlsx"  # <-- CHANGE THIS

df = pd.read_excel(file_name)

# Display first few rows to confirm it loaded correctly
print("✓ Data loaded successfully")
print(f"Shape: {df.shape[0]} rows, {df.shape[1]} columns")
print("\n--- First 10 rows ---")
print(df.head(10))

# ============================================================
# ANALYSIS SECTION
# ============================================================

# Calculate Tick Range (End - Start)
df['Tick_Range'] = df['End'] - df['Start']

# Display summary by Box
print("\n--- Summary by Box ---")
box_summary = df.groupby('Box').agg({
    'Start': 'first',
    'End': 'first',
    'Tick_Range': 'first',
    'Duration_': 'first',
    'Rating': 'first'
}).reset_index()
print(box_summary)

# Count by Rating
print("\n--- Rating Distribution ---")
print(df['Rating'].value_counts())

# Average Tick Range by Rating
print("\n--- Average Tick Range by Rating ---")
print(df.groupby('Rating')['Tick_Range'].mean().round(2))

# Average Duration by Rating
print("\n--- Average Duration by Rating ---")
print(df.groupby('Rating')['Duration_'].mean().round(2))

# ============================================================
# VISUALIZATION
# ============================================================

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Chart 1: Tick Range by Box (unique boxes only)
unique_boxes = df.drop_duplicates(subset=['Box'])
axes[0,0].bar(unique_boxes['Box'], unique_boxes['Tick_Range'], color='steelblue')
axes[0,0].set_title('Tick Range by Fractal Box')
axes[0,0].set_xlabel('Box')
axes[0,0].set_ylabel('Tick Range')
for i, v in enumerate(unique_boxes['Tick_Range']):
    axes[0,0].text(i, v + 1, str(v), ha='center', fontsize=9)

# Chart 2: Duration by Box
axes[0,1].bar(unique_boxes['Box'], unique_boxes['Duration_'], color='orange')
axes[0,1].set_title('Duration by Fractal Box')
axes[0,1].set_xlabel('Box')
axes[0,1].set_ylabel('Duration (bars)')
for i, v in enumerate(unique_boxes['Duration_']):
    axes[0,1].text(i, v + 0.3, str(v), ha='center', fontsize=9)

# Chart 3: Tick Range by Rating
df_unique = df.drop_duplicates(subset=['Box'])
rating_colors = {'High': 'green', 'Med': 'orange', 'Low': 'red'}
colors = [rating_colors.get(r, 'gray') for r in df_unique['Rating']]
axes[1,0].scatter(df_unique['Duration_'], df_unique['Tick_Range'], c=colors, s=100)
axes[1,0].set_xlabel('Duration (bars)')
axes[1,0].set_ylabel('Tick Range')
axes[1,0].set_title('Range vs Duration (colored by Rating)')
# Add legend
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor='green', label='High'),
                   Patch(facecolor='orange', label='Med'),
                   Patch(facecolor='red', label='Low')]
axes[1,0].legend(handles=legend_elements)

# Chart 4: Rating distribution pie chart
rating_counts = df_unique['Rating'].value_counts()
axes[1,1].pie(rating_counts.values, labels=rating_counts.index, autopct='%1.0f%%',
              colors=[rating_colors.get(r, 'gray') for r in rating_counts.index])
axes[1,1].set_title('Rating Distribution')

plt.tight_layout()
plt.show()

# ============================================================
# EXPORT RESULTS
# ============================================================
output_file = "mym_analysis_output.csv"
box_summary.to_csv(output_file, index=False)
print(f"\n✓ Summary exported to: {output_file}")
print("To download: Click folder icon (left sidebar) → right-click file → Download")
