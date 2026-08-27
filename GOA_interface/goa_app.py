from flask import Flask, render_template
import random
import copy

app = Flask(__name__)

# -----------------------------
# LOAD DATASET (same as before)
# -----------------------------
file_path = "datasets.txt"

with open(file_path, "r") as f:
    data = f.readlines()

courses = []
rooms = {}
mode = None

for line in data:
    line = line.strip()

    if line == "COURSES:":
        mode = "courses"
        continue

    if line == "ROOMS:":
        mode = "rooms"
        continue

    if line in {"CURRICULA:", "UNAVAILABILITY_CONSTRAINTS:", "END."}:
        mode = None
        continue

    if line == "":
        continue

    if mode == "courses":
        parts = line.split()
        courses.append({
            "course": parts[0],
            "teacher": parts[1],
            "students": int(parts[4])
        })

    if mode == "rooms":
        parts = line.split()
        rooms[parts[0]] = int(parts[1])

# -----------------------------
# PARAMETERS
# -----------------------------
days = 6
periods = 6
timeslots = [(d, p) for d in range(days) for p in range(periods)]
room_list = list(rooms.keys())

# -----------------------------
# GENERATE TIMETABLE
# -----------------------------
def generate_timetable():
    timetable = {}
    for c in courses:
        timetable[c["course"]] = (
            random.choice(room_list),
            random.choice(timeslots)
        )
    return timetable

# -----------------------------
# FITNESS
# -----------------------------
def fitness(timetable):
    conflicts = 0
    room_usage = {}
    teacher_usage = {}

    for c in courses:
        cid = c["course"]
        teacher = c["teacher"]
        students = c["students"]

        room, slot = timetable[cid]

        if (room, slot) in room_usage:
            conflicts += 1
        else:
            room_usage[(room, slot)] = cid

        if (teacher, slot) in teacher_usage:
            conflicts += 1
        else:
            teacher_usage[(teacher, slot)] = cid

        if students > rooms[room]:
            conflicts += 10

    return conflicts

# -----------------------------
# GOA FUNCTION
# -----------------------------
def run_goa():
    POP_SIZE = 50
    MAX_ITER = 300

    population = [generate_timetable() for _ in range(POP_SIZE)]

    best_solution = None
    best_score = float("inf")

    for _ in range(MAX_ITER):
        for sol in population:
            score = fitness(sol)
            if score < best_score:
                best_score = score
                best_solution = copy.deepcopy(sol)

        for sol in population:
            for course in sol:
                if random.random() < 0.6:
                    sol[course] = best_solution[course]
                else:
                    sol[course] = (
                        random.choice(room_list),
                        random.choice(timeslots)
                    )

    return best_solution

# -----------------------------
# ROUTE
# -----------------------------
@app.route("/")
def index():
    solution = run_goa()

    grid = [["" for _ in range(periods)] for _ in range(days)]

    for course, (room, (d, p)) in solution.items():
        grid[d][p] += f"{course}({room}) "

    return render_template("index.html", grid=grid)

# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)






