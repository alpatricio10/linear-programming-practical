from pulp import *

#########################
# EXERCISE 1: HOW TO CHOOSE OBJECTS FOR VACATION
#########################

# Vacation Objects
OBJECTS = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
VALUES = [10, 8, 12, 4, 5, 10, 6, 9, 7, 9]
WEIGHTS = [5, 7, 4, 3, 5, 3, 4, 6, 4, 6]

def optimize_vacation_objects(capacity):
    prob = LpProblem("VacationObjects", LpMaximize)
    
    # Create binary variables
    x = [LpVariable(f'x_{i}', cat=LpBinary) for i in range(len(OBJECTS))]

    # Objective: maximize total value
    prob += lpSum(VALUES[i] * x[i] for i in range(len(OBJECTS)))

    # Capacity constraint
    prob += lpSum(WEIGHTS[i] * x[i] for i in range(len(OBJECTS))) <= capacity

    # Solve and Suppress logs
    prob.solve(PULP_CBC_CMD(msg=0))

    if LpStatus[prob.status] != "Optimal":
        raise RuntimeError("Failed to find optimal solution")

    chosen = [OBJECTS[i] for i in range(len(OBJECTS)) if value(x[i]) == 1]
    total_value = value(prob.objective)
    total_weight = int(sum(WEIGHTS[i] for i in range(len(OBJECTS)) if value(x[i]) == 1))
    return chosen, total_value, total_weight

#### RESULTS ####    
# Bag capacity = 23 kg
# Chosen objects = A C D F G I
# Total value = 49.0, total weight = 23

# Bag capacity = 20 kg
# Chosen objects = A C F G I
# Total value = 45.0, total weight = 20

# Bag capacity = 26 kg
# Chosen objects = A C F G H I
# Total value = 54.0, total weight = 26

for weight in (23, 20, 26):
    chosen, v, w = optimize_vacation_objects(weight)
    print(f"Bag capacity = {weight} kg")
    print("Chosen objects =", " ".join(chosen))
    print(f"Total value = {v}, total weight = {w}\n")