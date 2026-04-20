import json
import random
from ortools.sat.python import cp_model

# === 1. Chargement des donnees JSON ===
with open("subjects.json", "r", encoding="utf-8") as f:
    subjects_data = json.load(f)
with open("rooms.json", "r", encoding="utf-8") as f:
    rooms_data = json.load(f)

# Extraire tous les cours
cours = []
for niveau, semestres in subjects_data["niveau"].items():
    for semestre, data in semestres.items():
        for subj in data["subjects"]:
            if subj.get("code"):
                cours.append(subj["code"])

# Extraire toutes les salles
salles = [room["num"] for room in rooms_data["Informatique"]]

# Jours et periodes
jours = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi"]
periodes = [1, 2, 3, 4, 5]

# Horaires des periodes
horaires = {
    1: "07h00-09h55",
    2: "10h05-12h55",
    3: "13h05-15h55",
    4: "16h05-18h55",
    5: "19h05-21h55"
}

# Pondérations (favoriser le matin)
w = {1: 5, 2: 4, 3: 3, 4: 2, 5: 1}

# === Menu pour choisir le pourcentage ===
print("Choisissez le pourcentage de données à charger :")
print("1. 10%")
print("2. 25%")
print("3. 50%")
print("4. 100%")

choix = input("Votre choix (1-4) : ")
pourcentages = {"1": 0.10, "2": 0.25, "3": 0.50, "4": 1.00}
p = pourcentages.get(choix, 1.00)

# Selection aleatoire des cours selon le pourcentage
nb_cours = int(len(cours) * p)
cours_selectionnes = random.sample(cours, nb_cours)
print(f"Nombre de cours chargés : {nb_cours} / {len(cours)}")

# === 2. Definition du modele ===
model = cp_model.CpModel()

# === 3. Variables de decision ===
x = {}
for c in cours_selectionnes:
    for d in jours:
        for p in periodes:
            for s in salles:
                x[(c, d, p, s)] = model.NewBoolVar(f"x_{c}_{d}_{p}_{s}")

# === 4. Contraintes ===
# Chaque cours une fois par semaine
for c in cours_selectionnes:
    model.Add(sum(x[(c, d, p, s)] for d in jours for p in periodes for s in salles) == 1)

# Pas de chevauchement de salles
for d in jours:
    for p in periodes:
        for s in salles:
            model.Add(sum(x[(c, d, p, s)] for c in cours_selectionnes) <= 1)

# === 5. Fonction objectif ===
model.Maximize(
    sum(w[p] * x[(c, d, p, s)] for c in cours_selectionnes for d in jours for p in periodes for s in salles)
)

# === 6. Resolution ===
solver = cp_model.CpSolver()
status = solver.Solve(model)

# === 7. Affichage des resultats ===
if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
    print("=== Emploi du temps  ===")
    for d in jours:
        print(f"\n--- {d} ---")
        for p in periodes:
            for c in cours_selectionnes:
                for s in salles:
                    if solver.Value(x[(c, d, p, s)]) == 1:
                        print(f"{horaires[p]} : {c} (Salle {s})")
else:
    print("Aucune solution trouvee.")

