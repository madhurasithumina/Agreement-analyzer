"""
Script to fix labels and create proper merged dataset
"""
import pandas as pd

print("Fixing labels and merging datasets...")

# Read all files
df1 = pd.read_excel('data legal 1.xlsx')
df2 = pd.read_excel('data legal 2.xlsx')

print(f"\nFile 1 (Legal): {len(df1)} rows")
print(f"File 2 (Illegal): {len(df2)} rows")

# Fix File 2 - change ENTAILMENT to VIOLATION
df2['Label'] = df2['Label'].str.replace('ENTAILMENT', 'VIOLATION', case=False)
df2['Label'] = df2['Label'].str.replace('ENTAILMENt', 'VIOLATION', case=False)

# Also fix the typo in File 1
df1['Label'] = df1['Label'].str.replace('ENTAILMENt', 'ENTAILMENT', case=False)

print("\n✓ Fixed labels in File 2 (ENTAILMENT → VIOLATION)")
print("✓ Fixed typo in File 1 (ENTAILMENt → ENTAILMENT)")

# Save updated File 2
df2.to_excel('data legal 2.xlsx', index=False)
print("✓ Saved updated File 2")

# Create merged dataset
df_merged = pd.concat([df1, df2], ignore_index=True)

print(f"\n=== Merged Dataset ===")
print(f"Total rows: {len(df_merged)}")
print("\nLabel distribution:")
print(df_merged['Label'].value_counts())

# Save merged file
df_merged.to_excel('data legal 3 merge.xlsx', index=False)
print("\n✓ Saved merged dataset to 'data legal 3 merge.xlsx'")

print("\n" + "="*60)
print("SUCCESS! Your data is now ready for training.")
print("="*60)
print(f"\nSummary:")
print(f"  - Legal clauses (ENTAILMENT): {len(df1)}")
print(f"  - Illegal clauses (VIOLATION): {len(df2)}")
print(f"  - Total training samples: {len(df_merged)}")
print(f"\nNext step: python run.py train")
