"""
GAMING TOURNAMENT MANAGEMENT SYSTEM  -  2026CSAE100
Run:  python gaming_tournament_simple.py      (for the chart: pip install matplotlib)

All parts share two variables:
  teams   = {"Team A": {"players": ["p1", "p2"], "played": 0, "wins": 0,
                        "draws": 0, "losses": 0, "points": 0}}
  matches = [{"id": 1, "team1": "Team A", "team2": "Team B",
              "score1": None, "score2": None, "status": "pending"}]

PART 1 - Anuj Kumar            : team registration
PART 2 - Devansh Dixit (0871)  : match scheduling
PART 3 - Yash Rathi            : score and ranking
PART 4 - Tanish Kumar          : file handling
PART 5 - Devansh Dixit (0877)  : main menu, report and chart (integration)
"""
import csv
import os

teams = {}
matches = []
FOLDER = os.path.dirname(os.path.abspath(__file__))   # files are saved next to this program


# ======================= PART 1 - ANUJ KUMAR : TEAM REGISTRATION =======================

# Asks for a whole number between low and high. Asks again until the input is valid.
def get_number(message, low, high):
    while True:
        try:
            number = int(input(message))
        except ValueError:
            print("Please enter a whole number.")
            continue
        if number >= low and number <= high:
            return number
        print("The number must be between", low, "and", high)


# Asks for a text (team or player name). It cannot be empty and cannot contain ";".
def get_text(message):
    while True:
        text = input(message).strip()
        if text == "":
            print("This cannot be empty.")
        elif ";" in text:
            print("The character ; is not allowed.")
        else:
            return text


# Registers a new team with its players. A team name can be used only once.
def register_team():
    if len(matches) > 0:
        print("The schedule is already created, so new teams cannot be added.")
        return
    name = get_text("Team name: ")
    for old_name in teams:
        if old_name.lower() == name.lower():
            print("This team already exists.")
            return
    count = get_number("Number of players (2-10): ", 2, 10)
    players = []
    for i in range(count):
        players.append(get_text("Player " + str(i + 1) + " name: "))
    teams[name] = {"players": players, "played": 0, "wins": 0,
                   "draws": 0, "losses": 0, "points": 0}
    print("Team", name, "registered.")


# Prints all registered teams and their players.
def view_teams():
    if len(teams) == 0:
        print("No teams registered yet.")
        return
    number = 1
    for name in teams:
        print(number, ".", name, "-", ", ".join(teams[name]["players"]))
        number += 1


# ===================== PART 2 - DEVANSH DIXIT (0871) : MATCH SCHEDULING =====================

# Makes a round-robin schedule: every team plays every other team exactly once.
# The inner loop starts after the outer team, so no pair comes twice.
def create_schedule():
    if len(teams) < 2:
        print("At least 2 teams are needed to create a schedule.")
        return
    if len(matches) > 0:
        answer = input("A schedule exists. A new one deletes all results. Continue? (y/n): ")
        if answer.strip().lower() != "y":
            print("Schedule not changed.")
            return
    matches.clear()
    for name in teams:                       # old results are gone, so reset the statistics
        for key in ["played", "wins", "draws", "losses", "points"]:
            teams[name][key] = 0
    names = list(teams)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            matches.append({"id": len(matches) + 1, "team1": names[i], "team2": names[j],
                            "score1": None, "score2": None, "status": "pending"})
    print("Schedule created:", len(matches), "match(es).")


# Prints all matches with their status and score.
def view_schedule():
    if len(matches) == 0:
        print("No schedule yet. Create the schedule first.")
        return
    print("ID  Match                          Status     Score")
    for match in matches:
        names = match["team1"] + " vs " + match["team2"]
        if match["status"] == "completed":
            score = str(match["score1"]) + " - " + str(match["score2"])
        else:
            score = "-"
        print(f"{match['id']:<4}{names:<31}{match['status']:<11}{score}")


# ====================== PART 3 - YASH RATHI : SCORE AND RANKING ======================

# Saves the score of one pending match and updates both teams (win 3, draw 1, loss 0).
def enter_result():
    pending = 0
    for match in matches:
        if match["status"] == "pending":
            print(match["id"], ":", match["team1"], "vs", match["team2"])
            pending += 1
    if pending == 0:
        print("No pending matches.")
        return
    match_id = get_number("Match ID (0 to cancel): ", 0, len(matches))
    if match_id == 0:
        return
    match = matches[match_id - 1]            # match 1 is at position 0, match 2 at position 1, ...
    if match["status"] == "completed":
        print("This match already has a result.")
        return
    score1 = get_number("Score of " + match["team1"] + " (0-99): ", 0, 99)
    score2 = get_number("Score of " + match["team2"] + " (0-99): ", 0, 99)
    match["score1"] = score1
    match["score2"] = score2
    match["status"] = "completed"

    team1 = teams[match["team1"]]
    team2 = teams[match["team2"]]
    team1["played"] += 1
    team2["played"] += 1
    if score1 > score2:                      # team 1 wins
        team1["wins"] += 1
        team1["points"] += 3
        team2["losses"] += 1
    elif score2 > score1:                    # team 2 wins
        team2["wins"] += 1
        team2["points"] += 3
        team1["losses"] += 1
    else:                                    # draw
        team1["draws"] += 1
        team2["draws"] += 1
        team1["points"] += 1
        team2["points"] += 1
    print("Result saved.")


# Sort key of one team. The minus sign puts the HIGHEST points (then wins) first.
def rank_key(name):
    return (-teams[name]["points"], -teams[name]["wins"], name)


# Returns the team names, best team first.
def get_ranking():
    return sorted(teams, key=rank_key)


# Returns the standings table as a list of text lines.
def standings_lines():
    lines = ["Rank Team            P   W   D   L  Pts"]
    rank = 1
    for name in get_ranking():
        t = teams[name]
        lines.append(f"{rank:<5}{name:<15}{t['played']:>2}{t['wins']:>4}{t['draws']:>4}"
                     f"{t['losses']:>4}{t['points']:>5}")
        rank += 1
    return lines


# Prints the standings table.
def show_standings():
    if len(teams) == 0:
        print("No teams registered yet.")
        return
    for line in standings_lines():
        print(line)


# ======================== PART 4 - TANISH KUMAR : FILE HANDLING ========================
TEAMS_FILE = os.path.join(FOLDER, "teams.csv")
MATCHES_FILE = os.path.join(FOLDER, "matches.csv")


# Saves teams and matches into two CSV files. An empty score (None) is saved as an empty cell.
def save_data():
    try:
        with open(TEAMS_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["name", "players", "played", "wins", "draws", "losses", "points"])
            for name in teams:
                t = teams[name]
                writer.writerow([name, ";".join(t["players"]), t["played"], t["wins"],
                                 t["draws"], t["losses"], t["points"]])
        with open(MATCHES_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "team1", "team2", "score1", "score2", "status"])
            for m in matches:
                score1 = "" if m["score1"] is None else m["score1"]
                score2 = "" if m["score2"] is None else m["score2"]
                writer.writerow([m["id"], m["team1"], m["team2"], score1, score2, m["status"]])
    except OSError:
        print("Could not save the data.")


# Loads the saved data when the program starts.
# If a file is missing or damaged, the program starts empty instead of crashing.
def load_data():
    try:
        with open(TEAMS_FILE, newline="") as file:
            for row in csv.DictReader(file):
                teams[row["name"]] = {"players": row["players"].split(";"),
                                      "played": int(row["played"]), "wins": int(row["wins"]),
                                      "draws": int(row["draws"]), "losses": int(row["losses"]),
                                      "points": int(row["points"])}
        with open(MATCHES_FILE, newline="") as file:
            for row in csv.DictReader(file):
                if row["team1"] not in teams or row["team2"] not in teams:
                    raise ValueError("match uses an unknown team")
                if row["status"] != "pending" and row["status"] != "completed":
                    raise ValueError("wrong status")
                score1 = int(row["score1"]) if row["score1"] != "" else None
                score2 = int(row["score2"]) if row["score2"] != "" else None
                matches.append({"id": int(row["id"]), "team1": row["team1"],
                                "team2": row["team2"], "score1": score1,
                                "score2": score2, "status": row["status"]})
    except FileNotFoundError:
        print("No saved data found. Starting a new tournament.")
        teams.clear()
        matches.clear()
    except (ValueError, KeyError):
        print("Saved files are damaged. Starting a new tournament.")
        teams.clear()
        matches.clear()


# ============ PART 5 - DEVANSH DIXIT (0877) : MAIN MENU, REPORT AND CHART ============

# Shows the final report on the screen and saves it in report.txt.
# It says "Winner" only when all matches are completed, otherwise "Current leader".
def show_report():
    if len(teams) == 0:
        print("No teams registered yet.")
        return
    done = 0
    for match in matches:
        if match["status"] == "completed":
            done += 1
    ranking = get_ranking()

    lines = ["GAMING TOURNAMENT REPORT", "------------------------"]
    if done == 0:
        lines.append("Leader: none yet (no results entered)")
    else:
        title = "Winner" if done == len(matches) else "Current leader"
        lines.append(title + ": " + ranking[0] + " (" + str(teams[ranking[0]]["points"]) + " points)")
        if len(ranking) > 1:
            lines.append("Runner-up: " + ranking[1] + " (" + str(teams[ranking[1]]["points"]) + " points)")
    lines.append("Teams: " + str(len(teams)) + "   Matches: " + str(len(matches))
                 + "   Completed: " + str(done))
    lines.append("")
    lines += standings_lines()
    lines.append("")
    lines.append("MATCH RESULTS")
    for match in matches:
        if match["status"] == "completed":
            lines.append(match["team1"] + " " + str(match["score1"]) + " - "
                         + str(match["score2"]) + " " + match["team2"])
        else:
            lines.append(match["team1"] + " vs " + match["team2"] + " (pending)")

    for line in lines:
        print(line)
    try:
        with open(os.path.join(FOLDER, "report.txt"), "w") as file:
            file.write("\n".join(lines) + "\n")
        print("Report saved in report.txt")
    except OSError:
        print("Could not save the report file.")


# Draws a bar chart of the points of every team (needs matplotlib).
def show_chart():
    if len(teams) == 0:
        print("No teams registered yet.")
        return
    names = get_ranking()
    points = []
    for name in names:
        points.append(teams[name]["points"])
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed. Install it with: pip install matplotlib")
        for i in range(len(names)):
            print(f"{names[i]:<15}{'#' * points[i]} {points[i]}")
        return
    plt.bar(names, points)
    plt.title("Points of each team")
    plt.ylabel("Points")
    plt.savefig(os.path.join(FOLDER, "points_chart.png"))
    print("Chart saved as points_chart.png")
    plt.show()


# The main menu. It loads the data first and saves it again when the user exits.
def main():
    load_data()
    try:
        while True:
            print("\n===== GAMING TOURNAMENT MANAGEMENT =====")
            print("1. Register Team")
            print("2. View Teams")
            print("3. Create Schedule")
            print("4. View Schedule")
            print("5. Enter Result")
            print("6. Standings")
            print("7. Report")
            print("8. Chart")
            print("9. Save and Exit")
            choice = input("Enter your choice (1-9): ").strip()
            if choice == "1":
                register_team()
            elif choice == "2":
                view_teams()
            elif choice == "3":
                create_schedule()
            elif choice == "4":
                view_schedule()
            elif choice == "5":
                enter_result()
            elif choice == "6":
                show_standings()
            elif choice == "7":
                show_report()
            elif choice == "8":
                show_chart()
            elif choice == "9":
                break
            else:
                print("Invalid choice. Please enter a number from 1 to 9.")
    except (KeyboardInterrupt, EOFError):
        print("\nProgram stopped.")
    save_data()
    print("Data saved. Goodbye!")


if __name__ == "__main__":
    main()
