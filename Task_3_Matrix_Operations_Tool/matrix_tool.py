import numpy as np
def read_int(message):
    """Keep asking until the user types a whole number greater than 0."""
    while True:
        try:
            value = int(input(message))
            if value > 0:
                return value
            print("  Please enter a number greater than 0.")
        except ValueError:
            print("  That is not a whole number. Try again.")
def read_matrix(name):
    """Ask the user for rows, columns and values. Return a NumPy matrix."""
    print(f"\n--- Enter Matrix {name} ---")
    rows = read_int("Number of rows: ")
    cols = read_int("Number of columns: ")
    print(f"Type {cols} numbers for each row, separated by spaces.")

    data = []
    for i in range(rows):
        while True:
            parts = input(f"Row {i + 1}: ").split()
            if len(parts) != cols:
                print(f"  You must enter exactly {cols} numbers.")
                continue
            try:
                data.append([float(x) for x in parts])
                break
            except ValueError:
                print("  Numbers only, please.")
    return np.array(data)
def show_matrix(title, matrix):
    """Print a matrix in a neat, aligned format."""
    print(f"\n{title}")
    print("-" * 40)
    for row in matrix:
        print("  ".join(f"{value:9.2f}" for value in row))
    print("-" * 40)
def add_matrices(a, b):
    if a.shape != b.shape:
        raise ValueError("Addition needs both matrices to have the SAME size.")
    return a + b


def subtract_matrices(a, b):
    if a.shape != b.shape:
        raise ValueError("Subtraction needs both matrices to have the SAME size.")
    return a - b


def multiply_matrices(a, b):
    if a.shape[1] != b.shape[0]:
        raise ValueError(
            "Multiplication needs columns of A to equal rows of B "
            f"(A has {a.shape[1]} columns, B has {b.shape[0]} rows)."
        )
    return np.dot(a, b)


def transpose_matrix(a):
    return a.T


def determinant(a):
    if a.shape[0] != a.shape[1]:
        raise ValueError("Determinant needs a SQUARE matrix (rows = columns).")
    return round(np.linalg.det(a), 4)

def show_menu():
    print("\n" + "=" * 40)
    print("        MATRIX OPERATIONS TOOL")
    print("=" * 40)
    print("1. Addition")
    print("2. Subtraction")
    print("3. Multiplication")
    print("4. Transpose")
    print("5. Determinant")
    print("6. Exit")
    print("=" * 40)
def main():
    while True:
        show_menu()
        choice = input("Choose an option (1-6): ").strip()

        if choice == "6":
            print("Thank you for using the Matrix Operations Tool. Goodbye!")
            break

        if choice not in ["1", "2", "3", "4", "5"]:
            print("Invalid choice. Please enter a number from 1 to 6.")
            continue

        try:
            if choice in ["1", "2", "3"]:
                a = read_matrix("A")
                b = read_matrix("B")
                show_matrix("Matrix A", a)
                show_matrix("Matrix B", b)

                if choice == "1":
                    show_matrix("Result: A + B", add_matrices(a, b))
                elif choice == "2":
                    show_matrix("Result: A - B", subtract_matrices(a, b))
                else:
                    show_matrix("Result: A x B", multiply_matrices(a, b))

            elif choice == "4":
                a = read_matrix("A")
                show_matrix("Matrix A", a)
                show_matrix("Result: Transpose of A", transpose_matrix(a))

            elif choice == "5":
                a = read_matrix("A")
                show_matrix("Matrix A", a)
                print(f"\nDeterminant of A = {determinant(a)}")

        except ValueError as error:
            print(f"\nError: {error}")

        input("\nPress Enter to return to the menu...")


if __name__ == "__main__":
    main()

