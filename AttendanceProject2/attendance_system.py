"""
ENHANCED STUDENT ATTENDANCE MANAGEMENT SYSTEM
=============================================
Features:
- ✅ Separate Present and Absent marking
- ✅ Editable date selection
- ✅ Add/Remove students dynamically
- ✅ Subject-wise tracking
- ✅ Overall attendance calculation
- ✅ CSV export
"""

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
import csv

class EnhancedAttendanceSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Enhanced Attendance Management System")
        self.root.geometry("1400x800")
        self.root.configure(bg="#f0f0f0")
        
        self.subjects = ["Deep Learning", "Cloud Computing", "Software Management", 
                        "Disaster Management", "Cyber Security", "Human Values", 
                        "Mobile Application Development"]
        
        self.init_database()
        self.load_students()
        self.create_widgets()
        
    def init_database(self):
        """Initialize SQLite database"""
        self.conn = sqlite3.connect('attendance.db')
        self.cursor = self.conn.cursor()
        
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS students (
                roll_no TEXT PRIMARY KEY,
                name TEXT NOT NULL
            )''')
        
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT,
                subject TEXT,
                date TEXT,
                status TEXT,
                FOREIGN KEY (roll_no) REFERENCES students(roll_no)
            )''')
        
        # Insert default students if database is empty
        self.cursor.execute('SELECT COUNT(*) FROM students')
        if self.cursor.fetchone()[0] == 0:
            default_students = [
                ("23705A3301", "Madhu"), ("23705A3302", "Kiran"),
                ("23705A3303", "Sai"), ("23705A3304", "Chenna"),
                ("23705A3305", "Mani"), ("23705A3306", "Suri"),
                ("23705A3307", "Babu"), ("23705A3308", "Vinay"),
                ("23705A3309", "Vishnu"), ("23705A3310", "Don")
            ]
            self.cursor.executemany('INSERT INTO students (roll_no, name) VALUES (?, ?)', default_students)
        
        self.conn.commit()
        
    def load_students(self):
        """Load students from database"""
        self.cursor.execute('SELECT roll_no, name FROM students ORDER BY roll_no')
        students = self.cursor.fetchall()
        self.roll_numbers = [s[0] for s in students]
        self.names = [s[1] for s in students]
        self.student_map = dict(students)
        
    def refresh_student_data(self):
        """Refresh student data after operations"""
        self.load_students()
        self.update_student_dropdowns()
        
    def update_student_dropdowns(self):
        """Update student dropdown menus"""
        student_options = [f"{roll} - {name}" for roll, name in self.student_map.items()]
        self.student_combo['values'] = student_options
        if student_options:
            self.student_combo.current(0)
        
    def create_widgets(self):
        """Create UI components"""
        # Title
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="ENHANCED ATTENDANCE MANAGEMENT SYSTEM", 
                              font=("Arial", 22, "bold"), bg="#2c3e50", fg="white")
        title_label.pack(pady=20)
        
        # Main container
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left panel - Take Attendance
        left_panel = tk.LabelFrame(main_frame, text="📋 Take Attendance", 
                                   font=("Arial", 14, "bold"), bg="white", padx=20, pady=20)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        # Subject selection
        tk.Label(left_panel, text="Select Subject:", font=("Arial", 11), bg="white").pack(anchor=tk.W, pady=(0, 5))
        self.subject_var = tk.StringVar()
        subject_combo = ttk.Combobox(left_panel, textvariable=self.subject_var, 
                                    values=self.subjects, state="readonly", width=35, font=("Arial", 10))
        subject_combo.pack(pady=(0, 20))
        if self.subjects:
            subject_combo.current(0)
        
        # Date selection
        date_frame = tk.Frame(left_panel, bg="white")
        date_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(date_frame, text="Select Date (YYYY-MM-DD):", font=("Arial", 11), bg="white").pack(anchor=tk.W, pady=(0, 5))
        
        date_input_frame = tk.Frame(date_frame, bg="white")
        date_input_frame.pack(fill=tk.X)
        
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.date_entry = tk.Entry(date_input_frame, textvariable=self.date_var, 
                             font=("Arial", 11), width=20)
        self.date_entry.pack(side=tk.LEFT, padx=(0, 5))
        
        tk.Button(date_input_frame, text="Today", command=self.set_today_date,
                 bg="#3498db", fg="white", font=("Arial", 9, "bold"), 
                 padx=10, pady=5).pack(side=tk.LEFT, padx=5)
        
        tk.Button(date_input_frame, text="Yesterday", command=self.set_yesterday_date,
                 bg="#9b59b6", fg="white", font=("Arial", 9, "bold"), 
                 padx=10, pady=5).pack(side=tk.LEFT)
        
        # Student count display
        self.student_count_label = tk.Label(left_panel, 
                                           text=f"Total Students: {len(self.student_map)}", 
                                           font=("Arial", 10, "italic"), bg="white", fg="#7f8c8d")
        self.student_count_label.pack(anchor=tk.W, pady=(0, 15))
        
        # NEW: Two separate sections for Present and Absent
        attendance_main_frame = tk.Frame(left_panel, bg="white")
        attendance_main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Present section
        present_frame = tk.LabelFrame(attendance_main_frame, text="✅ Mark Present Students", 
                                     font=("Arial", 11, "bold"), bg="#d5f4e6", padx=15, pady=10)
        present_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        tk.Label(present_frame, text="Enter roll numbers of PRESENT students:", 
                font=("Arial", 10), bg="#d5f4e6").pack(anchor=tk.W, pady=(0, 5))
        
        self.present_text = scrolledtext.ScrolledText(present_frame, width=40, height=6, 
                                                     font=("Arial", 10), wrap=tk.WORD)
        self.present_text.pack(pady=(0, 10), fill=tk.BOTH, expand=True)
        
        present_btn_frame = tk.Frame(present_frame, bg="#d5f4e6")
        present_btn_frame.pack(fill=tk.X)
        
        tk.Button(present_btn_frame, text="✓ Mark Present", command=self.mark_present,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold"), 
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(present_btn_frame, text="Clear", command=self.clear_present_text,
                 bg="#95a5a6", fg="white", font=("Arial", 10, "bold"), 
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT)
        
        # Absent section
        absent_frame = tk.LabelFrame(attendance_main_frame, text="❌ Mark Absent Students", 
                                    font=("Arial", 11, "bold"), bg="#fdeaea", padx=15, pady=10)
        absent_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(absent_frame, text="Enter roll numbers of ABSENT students:", 
                font=("Arial", 10), bg="#fdeaea").pack(anchor=tk.W, pady=(0, 5))
        
        self.absent_text = scrolledtext.ScrolledText(absent_frame, width=40, height=6, 
                                                    font=("Arial", 10), wrap=tk.WORD)
        self.absent_text.pack(pady=(0, 10), fill=tk.BOTH, expand=True)
        
        absent_btn_frame = tk.Frame(absent_frame, bg="#fdeaea")
        absent_btn_frame.pack(fill=tk.X)
        
        tk.Button(absent_btn_frame, text="✗ Mark Absent", command=self.mark_absent,
                 bg="#e74c3c", fg="white", font=("Arial", 10, "bold"), 
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(absent_btn_frame, text="Clear", command=self.clear_absent_text,
                 bg="#95a5a6", fg="white", font=("Arial", 10, "bold"), 
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT)
        
        # Helper text
        tk.Label(left_panel, text="💡 Tip: Enter 01, 02, 03 or full roll numbers in either section", 
                font=("Arial", 9, "italic"), bg="white", fg="#95a5a6").pack(anchor=tk.W, pady=(10, 0))
        
        # Right panel
        right_panel = tk.Frame(main_frame, bg="#f0f0f0")
        right_panel.grid(row=0, column=1, sticky="nsew")
        
        # Student Management frame
        mgmt_frame = tk.LabelFrame(right_panel, text="👥 Student Management", 
                                  font=("Arial", 14, "bold"), bg="white", padx=20, pady=15)
        mgmt_frame.pack(fill=tk.X, pady=(0, 15))
        
        btn_mgmt_frame = tk.Frame(mgmt_frame, bg="white")
        btn_mgmt_frame.pack(fill=tk.X)
        
        tk.Button(btn_mgmt_frame, text="➕ Add Student", command=self.add_student,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold"), 
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(btn_mgmt_frame, text="➖ Remove Student", command=self.remove_student,
                 bg="#e74c3c", fg="white", font=("Arial", 10, "bold"), 
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(btn_mgmt_frame, text="📋 View All", command=self.view_all_students,
                 bg="#3498db", fg="white", font=("Arial", 10, "bold"), 
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT)
        
        # Student selection frame
        student_frame = tk.LabelFrame(right_panel, text="📊 View Student Attendance", 
                                     font=("Arial", 14, "bold"), bg="white", padx=20, pady=15)
        student_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(student_frame, text="Select Student:", font=("Arial", 11), bg="white").pack(anchor=tk.W, pady=(0, 5))
        
        student_options = [f"{roll} - {name}" for roll, name in self.student_map.items()]
        self.student_var = tk.StringVar()
        self.student_combo = ttk.Combobox(student_frame, textvariable=self.student_var, 
                                    values=student_options, state="readonly", width=35, font=("Arial", 10))
        self.student_combo.pack(pady=(0, 15))
        if student_options:
            self.student_combo.current(0)
        
        btn_frame2 = tk.Frame(student_frame, bg="white")
        btn_frame2.pack(fill=tk.X)
        
        tk.Button(btn_frame2, text="📈 View Attendance", command=self.view_student_attendance,
                 bg="#3498db", fg="white", font=("Arial", 10, "bold"), 
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(btn_frame2, text="📊 Overall Report", command=self.view_overall_attendance,
                 bg="#9b59b6", fg="white", font=("Arial", 10, "bold"), 
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT)
        
        # Report display frame
        report_frame = tk.LabelFrame(right_panel, text="📄 Attendance Report", 
                                    font=("Arial", 14, "bold"), bg="white", padx=20, pady=20)
        report_frame.pack(fill=tk.BOTH, expand=True)
        
        self.report_text = scrolledtext.ScrolledText(report_frame, width=60, height=18, 
                                                    font=("Courier", 10), wrap=tk.WORD)
        self.report_text.pack(fill=tk.BOTH, expand=True)
        
        tk.Button(report_frame, text="💾 Export to CSV", command=self.export_to_csv,
                 bg="#16a085", fg="white", font=("Arial", 10, "bold"), 
                 padx=20, pady=8, cursor="hand2").pack(pady=(10, 0))
        
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
    
    def set_today_date(self):
        """Set date to today"""
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
    
    def set_yesterday_date(self):
        """Set date to yesterday"""
        yesterday = datetime.now() - timedelta(days=1)
        self.date_var.set(yesterday.strftime("%Y-%m-%d"))
    
    def validate_date(self, date_str):
        """Validate date format"""
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def clear_present_text(self):
        """Clear present text area"""
        self.present_text.delete(1.0, tk.END)
    
    def clear_absent_text(self):
        """Clear absent text area"""
        self.absent_text.delete(1.0, tk.END)
    
    def extract_roll_numbers(self, text_content):
        """Extract roll numbers from text"""
        called_rolls = set()
        words = text_content.replace(",", " ").replace("\n", " ").split()
        
        for word in words:
            word = word.strip().upper()
            for roll in self.roll_numbers:
                if roll == word or roll.endswith(word) or word in roll:
                    called_rolls.add(roll)
                    break
        
        return called_rolls
    
    def mark_present(self):
        """Mark students as present"""
        subject = self.subject_var.get()
        date = self.date_var.get().strip()
        
        if not subject:
            messagebox.showerror("Error", "Please select a subject!")
            return
        
        if not self.validate_date(date):
            messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD (e.g., 2025-10-28)")
            return
        
        if not self.student_map:
            messagebox.showerror("Error", "No students in the system! Please add students first.")
            return
        
        text_content = self.present_text.get(1.0, tk.END).strip()
        
        if not text_content:
            messagebox.showerror("Error", "Please enter roll numbers of present students!")
            return
        
        # Extract roll numbers
        present_rolls = self.extract_roll_numbers(text_content)
        
        if not present_rolls:
            messagebox.showerror("Error", "No valid roll numbers found!\n\nTip: Enter 01, 02, 03 or full roll numbers")
            return
        
        # Check for existing records
        existing_rolls = set()
        for roll in present_rolls:
            self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ? AND subject = ? AND date = ?',
                              (roll, subject, date))
            if self.cursor.fetchone()[0] > 0:
                existing_rolls.add(roll)
        
        if existing_rolls:
            existing_names = [f"{roll} ({self.student_map[roll]})" for roll in existing_rolls]
            confirm = messagebox.askyesno("⚠️ Attendance Exists", 
                                         f"Attendance already exists for:\n\n{', '.join(existing_names)}\n\n"
                                         f"Do you want to mark again?\n(This will create duplicate records)")
            if not confirm:
                return
        
        # Mark as present
        marked_students = []
        for roll in present_rolls:
            self.cursor.execute('INSERT INTO attendance (roll_no, subject, date, status) VALUES (?, ?, ?, ?)',
                              (roll, subject, date, "Present"))
            marked_students.append(self.student_map[roll])
        
        self.conn.commit()
        
        msg = f"✅ Students marked PRESENT successfully!\n\n"
        msg += f"Subject: {subject}\n"
        msg += f"Date: {date}\n"
        msg += f"Present Count: {len(present_rolls)}\n\n"
        msg += f"Present Students:\n{', '.join(marked_students)}"
        
        messagebox.showinfo("Success", msg)
        self.clear_present_text()
    
    def mark_absent(self):
        """Mark students as absent"""
        subject = self.subject_var.get()
        date = self.date_var.get().strip()
        
        if not subject:
            messagebox.showerror("Error", "Please select a subject!")
            return
        
        if not self.validate_date(date):
            messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD (e.g., 2025-10-28)")
            return
        
        if not self.student_map:
            messagebox.showerror("Error", "No students in the system! Please add students first.")
            return
        
        text_content = self.absent_text.get(1.0, tk.END).strip()
        
        if not text_content:
            messagebox.showerror("Error", "Please enter roll numbers of absent students!")
            return
        
        # Extract roll numbers
        absent_rolls = self.extract_roll_numbers(text_content)
        
        if not absent_rolls:
            messagebox.showerror("Error", "No valid roll numbers found!\n\nTip: Enter 01, 02, 03 or full roll numbers")
            return
        
        # Check for existing records
        existing_rolls = set()
        for roll in absent_rolls:
            self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ? AND subject = ? AND date = ?',
                              (roll, subject, date))
            if self.cursor.fetchone()[0] > 0:
                existing_rolls.add(roll)
        
        if existing_rolls:
            existing_names = [f"{roll} ({self.student_map[roll]})" for roll in existing_rolls]
            confirm = messagebox.askyesno("⚠️ Attendance Exists", 
                                         f"Attendance already exists for:\n\n{', '.join(existing_names)}\n\n"
                                         f"Do you want to mark again?\n(This will create duplicate records)")
            if not confirm:
                return
        
        # Mark as absent
        marked_students = []
        for roll in absent_rolls:
            self.cursor.execute('INSERT INTO attendance (roll_no, subject, date, status) VALUES (?, ?, ?, ?)',
                              (roll, subject, date, "Absent"))
            marked_students.append(self.student_map[roll])
        
        self.conn.commit()
        
        msg = f"❌ Students marked ABSENT successfully!\n\n"
        msg += f"Subject: {subject}\n"
        msg += f"Date: {date}\n"
        msg += f"Absent Count: {len(absent_rolls)}\n\n"
        msg += f"Absent Students:\n{', '.join(marked_students)}"
        
        messagebox.showinfo("Success", msg)
        self.clear_absent_text()
    
    def add_student(self):
        """Add a new student"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Student")
        dialog.geometry("450x250")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(dialog, text="➕ Add New Student", font=("Arial", 16, "bold"), 
                bg="white", fg="#27ae60").pack(pady=20)
        
        # Roll number
        roll_frame = tk.Frame(dialog, bg="white")
        roll_frame.pack(pady=10, padx=40, fill=tk.X)
        tk.Label(roll_frame, text="Roll Number:", font=("Arial", 11), 
                bg="white", width=13, anchor='w').pack(side=tk.LEFT)
        roll_entry = tk.Entry(roll_frame, font=("Arial", 11), width=22)
        roll_entry.pack(side=tk.LEFT, padx=10)
        
        # Name
        name_frame = tk.Frame(dialog, bg="white")
        name_frame.pack(pady=10, padx=40, fill=tk.X)
        tk.Label(name_frame, text="Name:", font=("Arial", 11), 
                bg="white", width=13, anchor='w').pack(side=tk.LEFT)
        name_entry = tk.Entry(name_frame, font=("Arial", 11), width=22)
        name_entry.pack(side=tk.LEFT, padx=10)
        
        def save_student():
            roll_no = roll_entry.get().strip().upper()
            name = name_entry.get().strip().title()
            
            if not roll_no or not name:
                messagebox.showerror("Error", "Please enter both roll number and name!")
                return
            
            try:
                self.cursor.execute('INSERT INTO students (roll_no, name) VALUES (?, ?)', 
                                  (roll_no, name))
                self.conn.commit()
                messagebox.showinfo("Success", f"✅ Student {name} ({roll_no}) added successfully!")
                self.refresh_student_data()
                self.student_count_label.config(text=f"Total Students: {len(self.student_map)}")
                dialog.destroy()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", f"❌ Roll number {roll_no} already exists!")
        
        btn_frame = tk.Frame(dialog, bg="white")
        btn_frame.pack(pady=25)
        
        tk.Button(btn_frame, text="✓ Add Student", command=save_student,
                 bg="#27ae60", fg="white", font=("Arial", 11, "bold"), 
                 padx=25, pady=10, cursor="hand2").pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="✕ Cancel", command=dialog.destroy,
                 bg="#e74c3c", fg="white", font=("Arial", 11, "bold"), 
                 padx=25, pady=10, cursor="hand2").pack(side=tk.LEFT)
        
        roll_entry.focus()
    
    def remove_student(self):
        """Remove a student"""
        if not self.student_map:
            messagebox.showwarning("Warning", "No students to remove!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Remove Student")
        dialog.geometry("500x350")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(dialog, text="➖ Remove Student", font=("Arial", 16, "bold"), 
                bg="white", fg="#e74c3c").pack(pady=20)
        
        tk.Label(dialog, text="⚠️ Warning: This will delete all attendance records!", 
                font=("Arial", 10), bg="white", fg="#e74c3c").pack(pady=(0, 10))
        
        # Student listbox
        list_frame = tk.Frame(dialog, bg="white")
        list_frame.pack(pady=10, padx=40, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        student_listbox = tk.Listbox(list_frame, font=("Arial", 11), 
                                     yscrollcommand=scrollbar.set, height=10)
        student_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=student_listbox.yview)
        
        for roll, name in self.student_map.items():
            student_listbox.insert(tk.END, f"{roll} - {name}")
        
        def delete_student():
            selection = student_listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Please select a student to remove!")
                return
            
            selected_text = student_listbox.get(selection[0])
            roll_no = selected_text.split(" - ")[0]
            name = self.student_map[roll_no]
            
            confirm = messagebox.askyesno("⚠️ Confirm Deletion", 
                                         f"Are you sure you want to remove:\n\n"
                                         f"{name} ({roll_no})?\n\n"
                                         f"This will delete ALL attendance records for this student!\n"
                                         f"This action CANNOT be undone!")
            
            if confirm:
                try:
                    self.cursor.execute('DELETE FROM attendance WHERE roll_no = ?', (roll_no,))
                    self.cursor.execute('DELETE FROM students WHERE roll_no = ?', (roll_no,))
                    self.conn.commit()
                    messagebox.showinfo("Success", f"✅ Student {name} ({roll_no}) removed successfully!")
                    self.refresh_student_data()
                    self.student_count_label.config(text=f"Total Students: {len(self.student_map)}")
                    dialog.destroy()
                except Exception as e:
                    messagebox.showerror("Error", f"❌ Failed to remove student: {str(e)}")
        
        btn_frame = tk.Frame(dialog, bg="white")
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="🗑️ Remove Student", command=delete_student,
                 bg="#e74c3c", fg="white", font=("Arial", 11, "bold"), 
                 padx=20, pady=10, cursor="hand2").pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="✕ Cancel", command=dialog.destroy,
                 bg="#95a5a6", fg="white", font=("Arial", 11, "bold"), 
                 padx=20, pady=10, cursor="hand2").pack(side=tk.LEFT)
    
    def view_all_students(self):
        """View all students"""
        self.report_text.delete(1.0, tk.END)
        
        report = f"{'='*70}\n"
        report += f"ALL STUDENTS LIST\n"
        report += f"{'='*70}\n"
        report += f"Total Students: {len(self.student_map)}\n"
        report += f"{'='*70}\n\n"
        
        if not self.student_map:
            report += "No students in the system!\n"
            report += "Click 'Add Student' to add new students.\n"
        else:
            for i, (roll, name) in enumerate(self.student_map.items(), 1):
                report += f"{i:2d}. {roll} - {name}\n"
        
        report += f"\n{'='*70}\n"
        
        self.report_text.insert(1.0, report)
    
    def view_student_attendance(self):
        """View individual student attendance"""
        selected = self.student_var.get()
        if not selected:
            messagebox.showerror("Error", "Please select a student!")
            return
        
        roll_no = selected.split(" - ")[0]
        name = self.student_map[roll_no]
        
        self.report_text.delete(1.0, tk.END)
        
        report = f"{'='*70}\n"
        report += f"ATTENDANCE REPORT FOR {name.upper()} ({roll_no})\n"
        report += f"{'='*70}\n\n"
        
        for subject in self.subjects:
            self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ? AND subject = ? AND status = ?',
                              (roll_no, subject, 'Present'))
            present = self.cursor.fetchone()[0]
            
            self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ? AND subject = ?',
                              (roll_no, subject))
            total = self.cursor.fetchone()[0]
            
            percentage = (present / total * 100) if total > 0 else 0
            
            report += f"{subject}:\n"
            report += f"  Present: {present}/{total} classes\n"
            report += f"  Attendance: {percentage:.2f}%\n\n"
        
        self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ? AND status = ?',
                          (roll_no, 'Present'))
        total_present = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ?', (roll_no,))
        total_classes = self.cursor.fetchone()[0]
        
        overall_percentage = (total_present / total_classes * 100) if total_classes > 0 else 0
        
        report += f"{'='*70}\n"
        report += f"OVERALL ATTENDANCE:\n"
        report += f"  Total Classes: {total_classes}\n"
        report += f"  Present: {total_present}\n"
        report += f"  Absent: {total_classes - total_present}\n"
        report += f"  Overall Percentage: {overall_percentage:.2f}%\n"
        report += f"{'='*70}\n"
        
        self.report_text.insert(1.0, report)
        
    def view_overall_attendance(self):
        """View overall attendance"""
        self.report_text.delete(1.0, tk.END)
        
        report = f"{'='*70}\n"
        report += f"OVERALL ATTENDANCE REPORT FOR ALL STUDENTS\n"
        report += f"{'='*70}\n\n"
        
        if not self.student_map:
            report += "No students in the system!\n"
        else:
            for roll, name in self.student_map.items():
                self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ? AND status = ?',
                                  (roll, 'Present'))
                total_present = self.cursor.fetchone()[0]
                
                self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ?', (roll,))
                total_classes = self.cursor.fetchone()[0]
                
                percentage = (total_present / total_classes * 100) if total_classes > 0 else 0
                
                report += f"{roll} - {name}:\n"
                report += f"  Present: {total_present}/{total_classes}\n"
                report += f"  Attendance: {percentage:.2f}%\n\n"
        
        self.report_text.insert(1.0, report)
        
    def export_to_csv(self):
        """Export to CSV"""
        if not self.student_map:
            messagebox.showwarning("Warning", "No students to export!")
            return
            
        try:
            filename = f"attendance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['Roll Number', 'Name', 'Subject', 'Present', 'Total', 'Attendance %'])
                
                for roll, name in self.student_map.items():
                    for subject in self.subjects:
                        self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ? AND subject = ? AND status = ?',
                                          (roll, subject, 'Present'))
                        present = self.cursor.fetchone()[0]
                        
                        self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ? AND subject = ?',
                                          (roll, subject))
                        total = self.cursor.fetchone()[0]
                        
                        percentage = (present / total * 100) if total > 0 else 0
                        writer.writerow([roll, name, subject, present, total, f"{percentage:.2f}"])
                
                writer.writerow([])
                writer.writerow(['OVERALL ATTENDANCE'])
                writer.writerow(['Roll Number', 'Name', 'Total Present', 'Total Classes', 'Overall %'])
                
                for roll, name in self.student_map.items():
                    self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ? AND status = ?',
                                      (roll, 'Present'))
                    total_present = self.cursor.fetchone()[0]
                    
                    self.cursor.execute('SELECT COUNT(*) FROM attendance WHERE roll_no = ?', (roll,))
                    total_classes = self.cursor.fetchone()[0]
                    
                    percentage = (total_present / total_classes * 100) if total_classes > 0 else 0
                    writer.writerow([roll, name, total_present, total_classes, f"{percentage:.2f}"])
            
            messagebox.showinfo("Success", f"✅ Report exported successfully!\n\nFile: {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"❌ Failed to export: {str(e)}")
    
    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()


def main():
    root = tk.Tk()
    app = EnhancedAttendanceSystem(root)
    root.mainloop()


if __name__ == "__main__":
    main()
