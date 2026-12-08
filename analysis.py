import pandas as pd
import matplotlib.pyplot as plt

# Read the CSV file into a table called df
df = pd.read_csv("students.csv")

print(df.head())        # first 5 rows
print(df.shape)         # (rows, columns)
print(df.isnull().sum())  # missing values in each column

# Average of one selected column
print("Average Maths marks:", df["Maths"].mean())

# Other basic numbers
print("Highest Maths marks:", df["Maths"].max())
print("Lowest Maths marks:", df["Maths"].min())

# Average of every subject
print(df[["Maths", "Science", "English"]].mean())

# Average Maths marks for boys vs girls
print(df.groupby("Gender")["Maths"].mean())

# A full summary in one line
print(df.describe())

subject_avg = df[["Maths", "Science", "English"]].mean()

plt.figure(figsize=(6, 4))
subject_avg.plot(kind="bar", color=["steelblue", "seagreen", "orange"])
plt.title("Average Marks by Subject")
plt.xlabel("Subject")
plt.ylabel("Average Marks")
plt.xticks(rotation=0)
plt.savefig("bar_chart.png")   # saves the picture
plt.show()                     # shows the picture
plt.figure(figsize=(6, 4))
plt.scatter(df["Study_Hours"], df["Maths"], color="purple")
plt.title("Study Hours vs Maths Marks")
plt.xlabel("Study Hours per Day")
plt.ylabel("Maths Marks")
plt.grid(True)
plt.savefig("scatter_plot.png")
plt.show()

corr = df.corr(numeric_only=True)   # only number columns

plt.figure(figsize=(7, 6))
plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
plt.colorbar(label="Correlation")
plt.xticks(range(len(corr.columns)), corr.columns, rotation=45)
plt.yticks(range(len(corr.columns)), corr.columns)

# Write the numbers inside each box
for i in range(len(corr)):
    for j in range(len(corr)):
        plt.text(j, i, round(corr.iloc[i, j], 2), ha="center", va="center")

plt.title("Correlation Heatmap")
plt.tight_layout()
plt.savefig("heatmap.png")
plt.show()