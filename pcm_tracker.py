import sqlite3
import os
from datetime import datetime

DB_NAME = 'academic_performance.db'

def clear_screen():
    os.system('clear')

def initialize_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS uace_scores (
        paper_id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT NOT NULL,         
        paper_number TEXT NOT NULL,    
        assessment_name TEXT NOT NULL, 
        percentage REAL NOT NULL,      
        grade TEXT NOT NULL,           
        points_earned INTEGER NOT NULL,
        exam_date TEXT NOT NULL
    )
    ''')
    conn.commit()
    conn.close()

def calculate_uace_grade(subject, percentage):
    p = percentage
    sub = subject.upper()

    # Subsidiary GP and ICT are always worth a maximum of 1 point
    if sub in ["GP", "GENERAL PAPER", "ICT"]:
        if p >= 40: return "D1" if sub == "GP" else "G1", 1  
        elif p >= 35: return "D2" if sub == "GP" else "G2", 1 
        else: return "F", 0         

    # Core Principal Scale: A=6, B=5, C=4, D=3, E=2, O=1, F=0
    if p >= 75: return "A", 6
    elif p >= 65: return "B", 5
    elif p >= 55: return "C", 4
    elif p >= 50: return "D", 3
    elif p >= 40: return "E", 2
    elif p >= 35: return "O", 1  
    else: return "F", 0

def add_new_score():
    clear_screen()
    print("=====================================")
    print("       RECORD NEW TEST MARKS         ")
    print("=====================================")
    
    print("Select Subject:")
    print(" 1. Physics\n 2. Chemistry\n 3. Mathematics\n 4. ICT\n 5. General Paper (GP)")
    sub_choice = input("Select option (1-5): ").strip()
    
    subjects = {"1": "Physics", "2": "Chemistry", "3": "Mathematics", "4": "ICT", "5": "GP"}
    subject = subjects.get(sub_choice, "Physics")
    
    print(f"\nEnter Paper Number:")
    if subject == "GP":
        print(" Note: General Paper has only 1 Paper.")
        paper_number = "Paper 1"
    elif subject in ["Mathematics", "ICT"]:
        print(f" Choose for {subject}: 1 or 2")
        p_num = input("Paper: ").strip().upper()
        paper_number = f"Paper {p_num}" if "PAPER" not in p_num else p_num
    else:
        print(f" Choose for {subject}: 1, 2, 3, or Practical")
        p_num = input("Paper: ").strip().upper()
        paper_number = f"Paper {p_num}" if "PAPER" not in p_num else p_num
    
    assessment_name = input("Enter Assessment Name (e.g., Mocks, Test): ").strip() or "Test"
    
    try:
        percentage = float(input("Enter percentage score obtained (0 - 100): "))
        if percentage < 0 or percentage > 100: raise ValueError
    except ValueError:
        print("\n[!] Invalid percentage. Record canceled.")
        input("Press Enter to continue...")
        return

    grade, points = calculate_uace_grade(subject, percentage)
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO uace_scores (subject, paper_number, assessment_name, percentage, grade, points_earned, exam_date)
        VALUES (?, ?, ?, ?, ?, ?, ?);
    ''', (subject, paper_number, assessment_name, percentage, grade, points, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()
    
    print(f"\n[+] Score saved! Grade: {grade} | Points: {points}")
    input("\nPress Enter to return to menu...")

def view_unified_table():
    clear_screen()
    print("=========================================================================================")
    print("                      UACE UNIFORM CORE MATRIX (6-POINT CORE SCALE)                      ")
    print("=========================================================================================")
    
    core_subjects = ["Mathematics", "Physics", "Chemistry", "ICT", "GP"]
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    print(f"{'SUBJECT':<13} | {'PAPER 1':<11} | {'PAPER 2':<11} | {'P3 / PRAC':<11} | {'EST. GRADE':<10} | {'POINTS':<6}")
    print("-" * 89)
    
    total_points = 0
    
    for sub in core_subjects:
        papers = ["Paper 1", "Paper 2", "Paper 3", "Practical"]
        cell_displays = {}
        total_sub_percentage = 0
        papers_counted = 0
        
        for p in papers:
            if sub == "GP" and p in ["Paper 2", "Paper 3", "Practical"]:
                cell_displays[p] = "N/A"
                continue
            if sub in ["Mathematics", "ICT"] and p in ["Paper 3", "Practical"]:
                cell_displays[p] = "N/A"
                continue
                
            cursor.execute('''
                SELECT percentage FROM uace_scores 
                WHERE UPPER(subject) = UPPER(?) AND UPPER(paper_number) = UPPER(?) 
                ORDER BY paper_id DESC LIMIT 2;
            ''', (sub, p))
            results = cursor.fetchall()
            
            if len(results) == 0:
                cell_displays[p] = "--"
            else:
                curr_p_score = results[0][0]
                total_sub_percentage += curr_p_score
                papers_counted += 1
                
                if len(results) == 1:
                    cell_displays[p] = f"{round(curr_p_score,1)}%"
                else:
                    prev_p_score = results[1][0]
                    diff = curr_p_score - prev_p_score
                    if diff > 0: cell_displays[p] = f"{round(curr_p_score,1)}%▲"
                    elif diff < 0: cell_displays[p] = f"{round(curr_p_score,1)}%▼"
                    else: cell_displays[p] = f"{round(curr_p_score,1)}%="

        if papers_counted > 0:
            subject_avg = total_sub_percentage / papers_counted
            sub_grade, sub_points = calculate_uace_grade(sub, subject_avg)
        else:
            sub_grade, sub_points = "--", 0
            
        total_points += sub_points
        
        if sub in ["Mathematics", "ICT", "GP"]:
            p3_disp = "N/A"
        else:
            p3_disp = cell_displays["Paper 3"] if cell_displays["Paper 3"] != "--" else cell_displays["Practical"]
            
        p2_disp = "N/A" if sub == "GP" else cell_displays["Paper 2"]
        
        print(f"{sub:<13} | {cell_displays['Paper 1']:<11} | {p2_disp:<11} | {p3_disp:<11} | {sub_grade:<10} | {sub_points:<6}")
        
    conn.close()
    print("-" * 89)
    print(f"TOTAL ESTIMATED CURRENT PERFORMANCE: {total_points} / 20 POINTS")
    print("-" * 89)
    
    print("\n>>> CONFIGURATION SCALE: [A=6 | B=5 | C=4 | D=3 | E=2 | O=1] + Subs (Max 2) <<<")
    if total_points >= 19:
        print("🏆 ELITE ZONE: Exceptional performance parameters.")
    elif total_points >= 15:
        print("⚡ COMPETITIVE ZONE: Solid foundation. Keep grinding those late-night blocks to maximize.")
    else:
        print("📈 WORK IN PROGRESS: Keep breaking down your complex problems step-by-step.")
        
    print("=========================================================================================")
    input("\nPress Enter to return to main menu...")

def main_menu():
    initialize_database()
    while True:
        clear_screen()
        print("=====================================")
        print("   UNIFIED PCM/ICT/GP REVISION ENGINE")
        print("=====================================")
        print(" 1. Input Current Test/Paper Scores")
        print(" 2. View Unified Master Table")
        print(" 3. Exit System")
        print("=====================================")
        choice = input("Select an option (1-3): ").strip()
        
        if choice == '1': add_new_score()
        elif choice == '2': view_unified_table()
        elif choice == '3': 
            clear_screen()
            print("System closed securely. Keep aiming for the 20 points!\n")
            break

if __name__ == "__main__":
    main_menu()
