import pandas as pd

df = pd.read_csv("DataWRML.csv", sep=";")

df.columns = df.columns.str.strip()

roles = ["Jungle", "Roam", "Mid Lane", "Gold Lane", "Exp Lane"]
hero_by_role = {role: [] for role in roles}

for index, row in df.iterrows():
    hero_role = str(row['Role']).strip()
    
    if hero_role in hero_by_role:
        hero_by_role[hero_role].append({
            'nama': row['Nama Hero'],
            'winrate': float(row['Winrate(%)'])
        })

for role in roles:
    print(f"Total Hero di role {role}: {len(hero_by_role[role])}")
    # Print 2 hero teratas dari masing-masing role sebagai sampel
    print(f"Contoh {role}: {hero_by_role[role][:2]}\n")


import time

print("\n=============================================")
print("  MEMULAI PENCARIAN DENGAN BRUTE FORCE")
print("=============================================")

start_time_bf = time.time()

best_winrate_bf = 0
best_team_bf = {}
kombinasi_diuji = 0

for jungler in hero_by_role["Jungle"]:
    for roamer in hero_by_role["Roam"]:
        for midlaner in hero_by_role["Mid Lane"]:
            for goldlaner in hero_by_role["Gold Lane"]:
                for explaner in hero_by_role["Exp Lane"]:
                    
                    kombinasi_diuji += 1
                    
                    current_winrate = (jungler['winrate'] + 
                                       roamer['winrate'] + 
                                       midlaner['winrate'] + 
                                       goldlaner['winrate'] + 
                                       explaner['winrate'])
                    
                    if current_winrate > best_winrate_bf:
                        best_winrate_bf = current_winrate
                        best_team_bf = {
                            "Jungle": jungler['nama'],
                            "Roam": roamer['nama'],
                            "Mid Lane": midlaner['nama'],
                            "Gold Lane": goldlaner['nama'],
                            "Exp Lane": explaner['nama']
                        }

end_time_bf = time.time()
waktu_eksekusi_bf = end_time_bf - start_time_bf

print(f"Total kombinasi yang dihitung: {kombinasi_diuji:,}")
print(f"Waktu eksekusi Brute Force: {waktu_eksekusi_bf:.4f} detik")
print(f"Total Winrate Maksimal: {best_winrate_bf:.2f}%")
print("Komposisi Tim Terbaik (Brute Force):")
for role, hero in best_team_bf.items():
    print(f"- {role}: {hero}")
print("=============================================\n")

import random

print("\n=============================================")
print("  MEMULAI PENCARIAN DENGAN BACKTRACKING")
print("=============================================")

start_time_bt = time.time()
best_winrate_bt = 0
best_team_bt = {}
iterasi_bt = 0

urutan_role = ["Jungle", "Roam", "Mid Lane", "Gold Lane", "Exp Lane"]

def max_possible_remaining(role_index):
    sisa_max = 0
    for i in range(role_index, len(urutan_role)):
        role = urutan_role[i]
        sisa_max += max([hero['winrate'] for hero in hero_by_role[role]])
    return sisa_max

def backtrack(role_index, current_team, current_winrate):
    global best_winrate_bt, best_team_bt, iterasi_bt
    
    if role_index == len(urutan_role):
        iterasi_bt += 1
        if current_winrate > best_winrate_bt:
            best_winrate_bt = current_winrate
            best_team_bt = current_team.copy()
        return

    if current_winrate + max_possible_remaining(role_index) <= best_winrate_bt:
        return

    role_sekarang = urutan_role[role_index]
    
    for hero in hero_by_role[role_sekarang]:
        current_team[role_sekarang] = hero['nama']
        backtrack(role_index + 1, current_team, current_winrate + hero['winrate'])
        del current_team[role_sekarang]

backtrack(0, {}, 0)

end_time_bt = time.time()
waktu_eksekusi_bt = end_time_bt - start_time_bt

print(f"Total iterasi Backtracking: {iterasi_bt:,} (Jauh lebih sedikit dari Brute Force karena Pruning!)")
print(f"Waktu eksekusi Backtracking: {waktu_eksekusi_bt:.4f} detik")
print(f"Total Winrate Maksimal: {best_winrate_bt:.2f}%")
print("Komposisi Tim Terbaik (Backtracking):")
for role, hero in best_team_bt.items():
    print(f"- {role}: {hero}")
print("=============================================\n")


print("\n=============================================")
print("  MEMULAI PENCARIAN DENGAN TABU SEARCH")
print("=============================================")

start_time_ts = time.time()

current_solution = {}
for role in urutan_role:
    current_solution[role] = random.choice(hero_by_role[role])

def calculate_total_winrate(team):
    return sum([hero['winrate'] for hero in team.values()])

best_solution_ts = current_solution.copy()
best_winrate_ts = calculate_total_winrate(best_solution_ts)

tabu_list = []
TABU_TENURE = 5 
MAX_ITERATIONS = 1000 

for i in range(MAX_ITERATIONS):
    neighbors = []
    for _ in range(10): 
        role_to_change = random.choice(urutan_role)
        new_hero = random.choice(hero_by_role[role_to_change])
        
        neighbor = current_solution.copy()
        neighbor[role_to_change] = new_hero
        neighbors.append(neighbor)
        
    best_neighbor = None
    best_neighbor_winrate = 0
    
    for neighbor in neighbors:
        winrate = calculate_total_winrate(neighbor)
        state = tuple(neighbor[r]['nama'] for r in urutan_role)
        
        if state not in tabu_list and winrate > best_neighbor_winrate:
            best_neighbor = neighbor
            best_neighbor_winrate = winrate
            best_state = state
            
    if best_neighbor is None:
        break
        
    current_solution = best_neighbor
    
    tabu_list.append(best_state)
    if len(tabu_list) > TABU_TENURE:
        tabu_list.pop(0) 
        
    if best_neighbor_winrate > best_winrate_ts:
        best_winrate_ts = best_neighbor_winrate
        best_solution_ts = best_neighbor.copy()

end_time_ts = time.time()
waktu_eksekusi_ts = end_time_ts - start_time_ts

print(f"Waktu eksekusi Tabu Search: {waktu_eksekusi_ts:.4f} detik (Iterasi: {MAX_ITERATIONS})")
print(f"Total Winrate Maksimal: {best_winrate_ts:.2f}%")
print("Komposisi Tim Terbaik (Tabu Search):")
for role, hero in best_solution_ts.items():
    print(f"- {role}: {hero['nama']}")
print("=============================================\n")


print("\n== KESIMPULAN WAKTU EKSEKUSI ==")
print(f"1. Brute Force : {waktu_eksekusi_bf:.4f} detik")
print(f"2. Backtracking: {waktu_eksekusi_bt:.4f} detik")
print(f"3. Tabu Search : {waktu_eksekusi_ts:.4f} detik")