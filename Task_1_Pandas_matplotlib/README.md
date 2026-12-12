# Task 1: Data Analysis and Visualization using Pandas and Matplotlib

## Objective
Load a CSV file using Pandas, perform basic data analysis such as calculating
averages, and create visualizations (bar chart, scatter plot and heatmap) using
Matplotlib. Then provide insights from the results.

## Dataset
- File: `students.csv`
- Size: 12 rows and 7 columns
- Columns: Name, Gender, Study_Hours, Attendance, Maths, Science, English
- Each row contains the study hours, attendance and subject marks of one student.

## Analysis Performed
1. Loaded the CSV file using `pd.read_csv()`.
2. Checked the first rows, shape and missing values of the data.
3. Calculated the average, highest and lowest Maths marks.
4. Calculated the average marks of all three subjects.
5. Compared average Maths marks of boys and girls using `groupby()`.
6. Generated summary statistics using `describe()`.
7. Calculated the correlation between all numeric columns.

## Key Results
| Measure | Value |
|---------|-------|
| Average Maths marks | 72.33 |
| Average Science marks | 73.58 |
| Average English marks | 73.83 |
| Highest Maths marks | 91 |
| Lowest Maths marks | 45 |
| Average Maths marks (Girls) | 77.17 |
| Average Maths marks (Boys) | 67.50 |

## Visualizations

### 1. Bar Chart: Average Marks by Subject
![Bar Chart](bar_chart.png)

### 2. Scatter Plot: Study Hours vs Maths Marks
![Scatter Plot](scatter_plot.png)

### 3. Heatmap: Correlation between Columns
![Heatmap](heatmap.png)

## Insights and Observations
- The average marks of the three subjects are very close to each other
  (Maths 72.33, Science 73.58, English 73.83), so students perform at a similar
  level across subjects.
- The scatter plot shows that students who study more hours tend to score higher
  Maths marks. The correlation between study hours and Maths marks is 0.98, which
  is a very strong positive relationship.
- Attendance has the strongest link with marks. Its correlation with Maths is 0.99,
  which means students with better attendance score higher.
- All three subjects are strongly correlated with each other (0.97 to 0.98),
  so a student who is good in one subject is usually good in the others.
- Girls scored a higher average in Maths (77.17) than boys (67.50) in this dataset.
- Limitation: the dataset has only 12 students, so these results show a pattern
  but may not apply to a larger group. A strong correlation also does not prove
  that one factor causes the other.

## How to Run
1. Install the required libraries:
   ```
   pip install -r requirements.txt
   ```
2. Run the program:
   ```
   python analysis.py
   ```

## Technologies Used
Python, Pandas, Matplotlib