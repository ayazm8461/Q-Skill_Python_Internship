# Task 3: Matrix Operations Tool

## Objective
Build an interactive command-line tool in Python using NumPy that lets users enter
matrices and perform common matrix operations, with results shown in a clear,
structured format.

## Features
- Addition of two matrices
- Subtraction of two matrices
- Multiplication of two matrices
- Transpose of a matrix
- Determinant of a square matrix
- Menu-driven interface that repeats until the user chooses Exit
- Input validation and clear error messages

## How It Works
1. The user picks an operation from the menu.
2. The program asks for the number of rows and columns, then the values row by row.
3. NumPy performs the calculation.
4. The input matrices and the result are displayed in aligned columns.

## Error Handling
- Non-numeric input is rejected and the user is asked again.
- Wrong number of values in a row is rejected.
- Addition and subtraction check that both matrices have the same size.
- Multiplication checks that columns of A equal rows of B.
- Determinant checks that the matrix is square.

## Example Output
```
Result: A + B
----------------------------------------
     6.00       8.00
    10.00      12.00
----------------------------------------
```

## How to Run
1. Install the library:
   ```
   pip install -r requirements.txt
   ```
2. Run the program:
   ```
   python matrix_tool.py
   ```

## Technologies Used
Python, NumPy