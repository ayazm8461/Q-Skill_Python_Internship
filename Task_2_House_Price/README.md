# House Price Prediction using Linear Regression

## Objective
Build a Linear Regression model that predicts house prices using features such as
area, number of rooms, and location-related factors.

## Dataset
- Source: Kaggle - Housing Prices Dataset
- File: `Housing.csv`
- Size: 545 rows and 13 columns
- Target column: `price`
- Features: area, bedrooms, bathrooms, stories, mainroad, guestroom, basement,
  hotwaterheating, airconditioning, parking, prefarea, furnishingstatus

## Preprocessing Steps
1. Checked the dataset for missing values.
2. Converted yes/no columns (mainroad, guestroom, basement, hotwaterheating,
   airconditioning, prefarea) into 1 and 0.
3. Applied one-hot encoding to the `furnishingstatus` column.
4. Separated the features (X) from the target (price).
5. Split the data into 80% training and 20% testing.

## Model
Linear Regression from scikit-learn, trained on the training set and evaluated on
the test set.

## Results
| Metric | Value |
|--------|-------|
| MAE    | [970043.4] |
| RMSE   | [1324506.96] |
| R2 Score | [0.653] |

Example prediction: a house with 5000 sq ft area, 3 bedrooms, 2 bathrooms,
2 stories, air conditioning and a preferred location was predicted at
about 7176345.68

## Visualization
The chart below compares actual and predicted prices. Dots close to the red dashed
line are accurate predictions.

![Actual vs Predicted](actual_vs_predicted.png)

## Insights
- The model's R2 score is your R2, so it explains about your R2 as percent % of the
  variation in house prices.
- Predictions are close to the ideal line for low and medium priced houses, but
  very expensive houses are underestimated.
- Features such as bathrooms, air conditioning, hot water heating and preferred
  area increase the predicted price.
- Accuracy could be improved by removing outliers, scaling the features, or trying
  models like Random Forest.

## How to Run
1. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
2. Run the program:
   ```
   python house_price.py
   ```

## Technologies Used
Python, Pandas, NumPy, Matplotlib, scikit-learn