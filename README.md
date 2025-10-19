# Linear Programming Practical

This repository contains two Python scripts for solving some linear programming problems using the PuLP library:

- **exercise-1-luggage.py**: Obtain the optimal set of objects to fit in a bag
- **exercise-2-paris.py**: Obtain the optimal set of sites to visit given multiple constraints and preferences.

Both scripts are designed to be run directly as standalone Python programs.

---

## Requirements

- Python 3.x
- PuLP library (`pip install pulp`)
- SciPy library (`pip install scipy`)

---

## Usage

### 1. Vacation Luggage Problem

**File:** `exercise-1-luggage.py`

**Description:**  
Selects the optimal set of items to pack for vacation, maximizing total value without exceeding a weight limit. The script prints the best selection for different bag capacities.

**How to run:**
python exercise-1-luggage.py

**Output:**  
For each tested bag capacity, the script prints:
- The chosen objects (by name)
- The total value
- The total weight

---

### 2. Paris Tourist Sites Problem

**File:** `exercise-2-paris.py`

**Description:**  
Helps select which Paris tourist sites to visit, maximizing the number of sites or meeting specific preferences, under time and budget constraints. The script supports various user preferences and prints the recommended site lists for each scenario, as well as site rankings and rank correlations.

**How to run:**
python exercise-2-paris.py

**Output:**  
- Recommended lists of sites for each scenario and preference combination
- Total number of sites, cost, and hours for each solution
- Rankings of sites by duration, appreciation, and price
- Kendall and Spearman rank correlation coefficients to compare rankings

---

## Notes

- All data and constraints are hardcoded as per the exercise requirements.
