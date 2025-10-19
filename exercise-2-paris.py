import numpy as np
from scipy.stats import kendalltau, spearmanr
from pulp import *

#########################
# EXERCISE 2: HOW TO VISIT PARIS
#########################

# Paris Sites
SITES = ["TE", "ML", "AT", "MO", "JT", "CA", "CP", "CN", "BS", "SC", "PC", "TM", "AC"]
HOURS = [4.5, 3, 1, 2, 1.5, 2, 2.5, 2, 2, 1.5, 0.75, 2, 1.5]
PRICES = [16.5, 14, 10.5, 11, 0, 10, 10, 7, 10, 8.5, 0, 12, 0]
STARS = [5, 4, 3, 2, 3, 4, 1, 5, 4, 1, 3, 2, 5]

# Distances
DIST = [
    [0.0, 3.8, 2.1, 2.4, 3.5, 4.2, 5.0, 4.4, 5.5, 4.2, 2.5, 3.1, 1.9], # TE
    [3.8, 0.0, 3.8, 1.1, 1.3, 3.3, 1.3, 1.1, 3.4, 0.8, 1.7, 2.5, 2.8], # ML
    [2.1, 3.8, 0.0, 3.1, 3.0, 5.8, 4.8, 4.9, 4.3, 4.6, 2.2, 4.4, 1.0], # AT
    [2.4, 1.1, 3.1, 0.0, 0.9, 3.1, 2.5, 2.0, 3.9, 1.8, 1.0, 2.3, 2.1], # MO
    [3.5, 1.3, 3.0, 0.9, 0.0, 4.2, 2.0, 2.4, 2.7, 2.0, 1.0, 3.4, 2.1], # JT
    [4.2, 3.3, 5.8, 3.1, 4.2, 0.0, 3.5, 2.7, 6.5, 2.6, 3.8, 1.3, 4.9], # CA
    [5.0, 1.3, 4.8, 2.5, 2.0, 3.5, 0.0, 0.85, 3.7, 0.9, 2.7, 3.4, 3.8], # CP
    [4.4, 1.1, 4.9, 2.0, 2.4, 2.7, 0.85, 0.0, 4.5, 0.4, 2.8, 2.7, 3.9], # CN
    [5.5, 3.4, 4.3, 3.9, 2.7, 6.5, 3.7, 4.5, 0.0, 4.2, 3.3, 5.7, 3.8], # BS
    [4.2, 0.8, 4.6, 1.8, 2.0, 2.6, 0.9, 0.4, 4.2, 0.0, 2.5, 2.6, 3.6], # SC
    [2.5, 1.7, 2.2, 1.0, 1.0, 3.8, 2.7, 2.8, 3.3, 2.5, 0.0, 3.0, 1.2], # PC
    [3.1, 2.5, 4.4, 2.3, 3.4, 1.3, 3.4, 2.7, 5.7, 2.6, 3.0, 0.0, 2.1], # TM
    [1.9, 2.8, 1.0, 2.1, 2.1, 4.9, 3.8, 3.9, 3.8, 3.6, 1.2, 2.1, 0.0], # AC
]

def optimize_paris_sites(budget=75, max_hours=14, must_include=None, forbidden=None, imply=None, prefer_closest=False):
    prob = LpProblem("ParisSites", LpMaximize)

    # Create binary variables
    x = [LpVariable(f"x_{i}", cat=LpBinary) for i in range(len(SITES))]

    # Objective: maximize number of sites visited 
    # Assume that the time to walk between sites does NOT count towards the time constraint
    obj = lpSum(x)
    if prefer_closest:
        for i in range(len(SITES)):
            for j in range(i+1, len(SITES)):
                if DIST[i][j] <= 1.0:
                    # If prefer closest, add a "bonus" term to prefer two close spots over one spot
                    y = LpVariable(f"y_{i}_{j}", cat=LpBinary)
                    prob += y <= x[i]
                    prob += y <= x[j]
                    prob += y >= x[i] + x[j] - 1
                    obj += 0.001 * y
    prob += obj

    # Budget and time constraints
    prob += lpSum(PRICES[i]*x[i] for i in range(len(SITES))) <= budget
    prob += lpSum(HOURS[i]*x[i] for i in range(len(SITES))) <= max_hours

    # If prefer to visit certain spots (i.e. I must visit a)
    if must_include: 
        for i in must_include:
            prob += x[i] == 1

    # If prefer to include only one spot in a pair (i.e. if I visit a, then I must not visit b)
    if forbidden:
        for ia, ib in forbidden:
            prob += x[ia] + x[ib] <= 1

    # If prefer to visit a pair of spots (i.e. if I visit a, then I must visit b)
    if imply:
        for ia, ib in imply:
            prob += x[ia] <= x[ib]

    # Solve and Suppress logs
    prob.solve(PULP_CBC_CMD(msg=0))

    solution = [SITES[i] for i in range(len(SITES)) if value(x[i]) == 1]
    total_cost = sum(PRICES[i] for i in range(len(SITES)) if value(x[i]) == 1)
    total_hours = sum(HOURS[i] for i in range(len(SITES)) if value(x[i]) == 1)

    return solution, value(obj), total_cost, total_hours

def is_identical(a, b):
    return sorted(a) == sorted(b)

def print_solution(label, sol, count, cost, hours):
    print(f"{label}:", sol, f"Count={int(count)}, Cost={cost:.2f}, Hours={hours:.2f}")

#### SOLUTIONS WITH DIFFERENT BUDGET AND DURATIONS ####
# ListVisit 1
ListVisit1, count, cost, hours = optimize_paris_sites()
print_solution("ListVisit 1 - 75€, 14h", ListVisit1, count, cost, hours)

# Less budget
print_solution("If 65€, 14h", *optimize_paris_sites(budget=65))

# larger budget, less time
print_solution("If 90€, 10h", *optimize_paris_sites(budget=90, max_hours=10))

#### SOLUTIONS WITH DIFFERENT PREFERENCES ####

print()

# Preference 1: prefer close pairs
ListPref1, count, cost, hours = optimize_paris_sites(prefer_closest=True)
print_solution("Preference 1 only", ListPref1, count, cost, hours)
print("Different from ListVisit 1? ", not(is_identical(ListVisit1, ListPref1)))

# Preference 2: Must include TE, CA (indices 0 and 5)
ListPref2, count, cost, hours = optimize_paris_sites(must_include=[0,5])
print_solution("Preference 2 only", ListPref2, count, cost, hours)
print("Different from ListVisit 1? ", not(is_identical(ListVisit1, ListPref2)))

# Preference 3: If AC (12) then not SC (9)
ListPref3, count, cost, hours = optimize_paris_sites(forbidden=[(12,9)])
print_solution("Preference 3 only", ListPref3, count, cost, hours)
print("Different from ListVisit 1? ", not(is_identical(ListVisit1, ListPref3)))

# Preference 4: Must include AT (2)
ListPref4, count, cost, hours = optimize_paris_sites(must_include=[2])
print_solution("Preference 4 only", ListPref4, count, cost, hours)
print("Different from ListVisit 1? ", not(is_identical(ListVisit1, ListPref4)))

# Preference 5: If ML (1) then MO (3)
ListPref5, count, cost, hours = optimize_paris_sites(imply=[(1,3)])
print_solution("Preference 5 only", ListPref5, count, cost, hours)
print("Different from ListVisit 1? ", not(is_identical(ListVisit1, ListPref5)))


#### SOLUTIONS WITH COMBINED PREFERENCES ####

print()

# Pref 1: prefer_closest=True
# Pref 2: must_include=[0,5]
# Pref 3: forbidden=[(12,9)]
# Pref 4: must_include=[2]
# Pref 5: imply=[(1,3)]

# Preferences 1 and 2
print_solution("Preference 1 and 2", *optimize_paris_sites(prefer_closest=True, must_include=[0,5]))

# Preferences 1 and 3
print_solution("Preference 1 and 3", *optimize_paris_sites(prefer_closest=True, forbidden=[(12,9)]))

# Preferences 1 and 4
print_solution("Preference 1 and 4", *optimize_paris_sites(prefer_closest=True, must_include=[2]))

# Preferences 2 and 5
print_solution("Preference 2 and 5", *optimize_paris_sites(must_include=[0,5], imply=[(1,3)]))

# Preferences 3 and 4
print_solution("Preference 3 and 4", *optimize_paris_sites(forbidden=[(12,9)], must_include=[2]))

# Preferences 4 and 5
print_solution("Preference 4 and 5", *optimize_paris_sites(must_include=[2], imply=[(1,3)]))

# Preferences 1, 2 and 4
print_solution("Preference 1, 2 and 4", *optimize_paris_sites(prefer_closest=True, must_include=[0,5,2]))

# Preferences 2, 3 and 5
print_solution("Preference 2, 3 and 5", *optimize_paris_sites(must_include=[0,5], forbidden=[(12,9)], imply=[(1,3)]))

# Preferences 2, 3, 4 and 5
print_solution("Preference 2, 3, 4 and 5", *optimize_paris_sites(must_include=[0,5,2], forbidden=[(12,9)], imply=[(1,3)]))

# Preferences 1, 2, 4 and 5
print_solution("Preference 1, 2, 4 and 5", *optimize_paris_sites(prefer_closest=True, must_include=[0,5,2], imply=[(1,3)]))

# Preferences 1, 2, 3, 4 and 5
print_solution("Preference 1, 2, 3, 4 and 5", *optimize_paris_sites(prefer_closest=True, must_include=[0,5,2], forbidden=[(12,9)], imply=[(1,3)]))

#### RANKINGS ####

print()

def get_ranking(criteria, reverse):
    return sorted(range(len(criteria)), key=lambda i: criteria[i], reverse=reverse)

def print_criterion_ranking(order, names, label):
    ranking = ' > '.join(names[i] for i in order)
    print(f"{label}: {ranking}")

def indices_to_ranking(order):
    rank = [0]*len(order)
    for position, idx in enumerate(order):
        rank[idx] = position
    return rank

# Rankings: lists of indices 
rank_dur = get_ranking(HOURS, False)     # Minimize duration
rank_app = get_ranking(STARS, True)      # Maximize appreciations
rank_pri = get_ranking(PRICES, False)    # Minimize price

print_criterion_ranking(rank_dur, SITES, "Duration (shortest to longest)")
print_criterion_ranking(rank_app, SITES, "Appreciation (best to worst)")
print_criterion_ranking(rank_pri, SITES, "Price (cheapest to most expensive)")
print()

rank_dur_ord = indices_to_ranking(rank_dur)
rank_app_ord = indices_to_ranking(rank_app)
rank_pri_ord = indices_to_ranking(rank_pri)

# Correlation calculations
tau_dur_app, _ = kendalltau(rank_dur_ord, rank_app_ord)
tau_dur_pri, _ = kendalltau(rank_dur_ord, rank_pri_ord)
tau_app_pri, _ = kendalltau(rank_app_ord, rank_pri_ord)

rho_dur_app, _ = spearmanr(rank_dur_ord, rank_app_ord)
rho_dur_pri, _ = spearmanr(rank_dur_ord, rank_pri_ord)
rho_app_pri, _ = spearmanr(rank_app_ord, rank_pri_ord)

print(f"Kendall correlation (duration vs appreciation): {tau_dur_app:.2f}")
print(f"Kendall correlation (duration vs price): {tau_dur_pri:.2f}")
print(f"Kendall correlation (appreciation vs price): {tau_app_pri:.2f}\n")

print(f"Spearman correlation (duration vs appreciation): {rho_dur_app:.2f}")
print(f"Spearman correlation (duration vs price): {rho_dur_pri:.2f}")
print(f"Spearman correlation (appreciation vs price): {rho_app_pri:.2f}")