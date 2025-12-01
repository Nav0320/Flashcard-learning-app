import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog
import json
import os
import random
from datetime import datetime

DATA_FILE = "flashcards.json"

def load_from_file():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        messagebox.showerror("Load Error", f"Failed to load {DATA_FILE}: {e}")
        return []

def save_to_file():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(flashcards, f, ensure_ascii=False, indent=2)
    except Exception as e:
        messagebox.showerror("Save Error", f"Failed to save {DATA_FILE}: {e}")

def export_cards():
    path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files","*.json"),("All files","*.*")])
    if not path:
        return
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(flashcards, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("Export", f"Exported to {path}")
    except Exception as e:
        messagebox.showerror("Export Error", str(e))

def add_card():
    def save_card():
        term = term_entry.get().strip()
        definition = def_entry.get().strip()
        category = category_entry.get().strip() or "General"
        if term == "" or definition == "":
            messagebox.showwarning("Input Error", "Both Term and Definition are required.")
            return
        card = {
            "term": term,
            "definition": definition,
            "learned": False,
            "category": category,
            "timestamp": datetime.utcnow().isoformat()
        }
        flashcards.append(card)
        save_to_file()
        messagebox.showinfo("Success", f"Card '{term}' added!")
        add_window.destroy()
        refresh_stats()

    add_window = tk.Toplevel(root)
    add_window.title("Add Flashcard")

    tk.Label(add_window, text="Term / Question:").pack(pady=5)
    term_entry = tk.Entry(add_window, width=50)
    term_entry.pack(pady=5)

    tk.Label(add_window, text="Definition / Answer:").pack(pady=5)
    def_entry = tk.Entry(add_window, width=50)
    def_entry.pack(pady=5)

    tk.Label(add_window, text="Category (optional):").pack(pady=5)
    category_entry = tk.Entry(add_window, width=50)
    category_entry.pack(pady=5)

    tk.Button(add_window, text="Save Card", command=save_card).pack(pady=10)

def edit_card(card):
    def save_edit():
        term = term_entry.get().strip()
        definition = def_entry.get().strip()
        category = category_entry.get().strip() or "General"
        if term == "" or definition == "":
            messagebox.showwarning("Input Error", "Both Term and Definition are required.")
            return
        card['term'] = term
        card['definition'] = definition
        card['category'] = category
        card['timestamp'] = datetime.utcnow().isoformat()
        save_to_file()
        messagebox.showinfo("Saved", "Card updated.")
        edit_window.destroy()
        refresh_stats()

    edit_window = tk.Toplevel(root)
    edit_window.title("Edit Flashcard")

    tk.Label(edit_window, text="Term / Question:").pack(pady=5)
    term_entry = tk.Entry(edit_window, width=50)
    term_entry.insert(0, card.get('term',''))
    term_entry.pack(pady=5)

    tk.Label(edit_window, text="Definition / Answer:").pack(pady=5)
    def_entry = tk.Entry(edit_window, width=50)
    def_entry.insert(0, card.get('definition',''))
    def_entry.pack(pady=5)

    tk.Label(edit_window, text="Category (optional):").pack(pady=5)
    category_entry = tk.Entry(edit_window, width=50)
    category_entry.insert(0, card.get('category','General'))
    category_entry.pack(pady=5)

    tk.Button(edit_window, text="Save Changes", command=save_edit).pack(pady=10)

def delete_card(card):
    if messagebox.askyesno("Confirm Delete", f"Delete card '{card['term']}'?"):
        try:
            flashcards.remove(card)
            save_to_file()
            messagebox.showinfo("Deleted", "Card deleted.")
            refresh_stats()
        except ValueError:
            messagebox.showerror("Error", "Card not found.")

def view_cards(filtered=None):
    # make index/view local to this view session and use nonlocal in nested mutators
    current_index = 0
    current_view = filtered if filtered is not None else flashcards.copy()

    if not current_view:
        messagebox.showinfo("No Cards", "No flashcards to show.")
        return

    def show_card():
        if current_view:
            card = current_view[current_index]
            term_label.config(text=f"Term: {card['term']}")
            def_label.config(text=f"Definition: {card['definition']}")
            status_label.config(text=f"Learned: {'Yes' if card.get('learned', False) else 'No'}")
            cat_label.config(text=f"Category: {card.get('category','General')}")
            pos_label.config(text=f"{current_index+1} / {len(current_view)}")

    def next_card():
        nonlocal current_index
        if current_index < len(current_view) - 1:
            current_index += 1
            show_card()

    def prev_card():
        nonlocal current_index
        if current_index > 0:
            current_index -= 1
            show_card()

    def mark_learned():
        card = current_view[current_index]
        card['learned'] = True
        save_to_file()
        show_card()
        refresh_stats()

    def do_edit():
        card = current_view[current_index]
        edit_card(card)
        # edit_card opens a window; after editing the underlying object changes, refresh display
        show_card()

    def do_delete():
        nonlocal current_index, current_view
        card = current_view[current_index]
        if not messagebox.askyesno("Confirm Delete", f"Delete card '{card.get('term','')}'?"):
            return
        try:
            # remove from main list if present
            if card in flashcards:
                flashcards.remove(card)
            # remove from current view
            if card in current_view:
                current_view.remove(card)
            save_to_file()
            messagebox.showinfo("Deleted", "Card deleted.")
            # adjust index and either show next card or close view if none left
            if current_view:
                if current_index >= len(current_view):
                    current_index = max(0, len(current_view) - 1)
                show_card()
            else:
                view_window.destroy()
            refresh_stats()
        except ValueError:
            messagebox.showerror("Error", "Card not found.")

    view_window = tk.Toplevel(root)
    view_window.title("View Flashcards")
    view_window.geometry("500x300")

    term_label = tk.Label(view_window, text="", font=("Arial", 14))
    term_label.pack(pady=5)
    def_label = tk.Label(view_window, text="", font=("Arial", 12))
    def_label.pack(pady=5)
    status_label = tk.Label(view_window, text="", font=("Arial", 10))
    status_label.pack(pady=2)
    cat_label = tk.Label(view_window, text="", font=("Arial", 10))
    cat_label.pack(pady=2)
    pos_label = tk.Label(view_window, text="", font=("Arial", 9))
    pos_label.pack(pady=2)

    nav_frame = tk.Frame(view_window)
    nav_frame.pack(pady=10)
    tk.Button(nav_frame, text="Previous", command=prev_card).pack(side=tk.LEFT, padx=5)
    tk.Button(nav_frame, text="Next", command=next_card).pack(side=tk.LEFT, padx=5)
    tk.Button(nav_frame, text="Mark Learned", command=mark_learned).pack(side=tk.LEFT, padx=5)
    tk.Button(nav_frame, text="Edit", command=do_edit).pack(side=tk.LEFT, padx=5)
    tk.Button(nav_frame, text="Delete", command=do_delete).pack(side=tk.LEFT, padx=5)

    show_card()

def filter_cards():
    def show_filtered():
        choice = var.get()
        if choice == "All":
            view_cards(flashcards)
        elif choice == "Unlearned":
            unlearned = [c for c in flashcards if not c.get('learned', False)]
            view_cards(unlearned)
        else:
            # category chosen
            cat = choice
            filtered = [c for c in flashcards if c.get('category','General') == cat]
            view_cards(filtered)
        filter_window.destroy()

    filter_window = tk.Toplevel(root)
    filter_window.title("Filter Cards")

    var = tk.StringVar(value="All")
    tk.Radiobutton(filter_window, text="All Cards", variable=var, value="All").pack(anchor=tk.W, padx=10, pady=5)
    tk.Radiobutton(filter_window, text="Unlearned Only", variable=var, value="Unlearned").pack(anchor=tk.W, padx=10, pady=5)

    # dynamic categories
    cats = sorted(set([c.get('category','General') for c in flashcards]))
    for c in cats:
        tk.Radiobutton(filter_window, text=f"Category: {c}", variable=var, value=c).pack(anchor=tk.W, padx=10, pady=2)

    tk.Button(filter_window, text="Apply Filter", command=show_filtered).pack(pady=10)

def search_cards():
    query = simpledialog.askstring("Search", "Enter keyword to search (term or definition):")
    if query is None or query.strip() == "":
        return
    query = query.strip().lower()
    results = [c for c in flashcards if query in c.get('term','').lower() or query in c.get('definition','').lower()]
    if not results:
        messagebox.showinfo("Search", "No cards match your query.")
        return
    view_cards(results)

def show_summary():
    total = len(flashcards)
    learned = sum(1 for c in flashcards if c.get('learned', False))
    to_review = total - learned
    percent = (learned / total * 100) if total else 0
    messagebox.showinfo("Summary", f"Total Cards: {total}\nLearned: {learned}\nTo Review: {to_review}\nProgress: {percent:.1f}%")

def start_quiz():
    if not flashcards:
        messagebox.showinfo("Quiz", "No flashcards available.")
        return
    # choose category or all
    cats = sorted(set([c.get('category','General') for c in flashcards]))
    cats_display = ["All"] + cats
    choice = simpledialog.askstring("Quiz", f"Choose category: {', '.join(cats_display)}\\nType name or 'All'")
    if choice is None:
        return
    choice = choice.strip()
    pool = flashcards if choice.lower() == "all" or choice == "" else [c for c in flashcards if c.get('category','General') == choice]
    if not pool:
        messagebox.showinfo("Quiz", "No cards in that category.")
        return

    random.shuffle(pool)
    score = 0
    total = len(pool)
    for card in pool:
        ans = simpledialog.askstring("Quiz - Answer", f"Term: {card['term']}\\nType your answer:")
        if ans is None:
            # user cancelled quiz
            break
        # basic check: containing keywords in answer or exact match (case-insensitive)
        if ans.strip().lower() in card.get('definition','').lower() or card.get('definition','').lower() in ans.strip().lower():
            messagebox.showinfo("Result", "Correct!")
            score += 1
            card['learned'] = True
        else:
            messagebox.showinfo("Result", f"Incorrect.\\nCorrect: {card.get('definition','')}")
    save_to_file()
    messagebox.showinfo("Quiz Finished", f"Score: {score} / {total}")
    refresh_stats()

def refresh_stats():
    total = len(flashcards)
    learned = sum(1 for c in flashcards if c.get('learned', False))
    stat_label.config(text=f"Cards: {total} | Learned: {learned} | Progress: {learned}/{total}")

def import_cards():
    path = filedialog.askopenfilename(filetypes=[("JSON files","*.json"),("All files","*.*")])
    if not path:
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # basic validation: list of dicts with term/definition
        added = 0
        for item in data:
            if isinstance(item, dict) and 'term' in item and 'definition' in item:
                if 'category' not in item:
                    item['category'] = 'General'
                if 'learned' not in item:
                    item['learned'] = False
                flashcards.append(item)
                added += 1
        save_to_file()
        messagebox.showinfo("Import", f"Imported {added} cards from {os.path.basename(path)}")
        refresh_stats()
    except Exception as e:
        messagebox.showerror("Import Error", str(e))

# Main GUI
root = tk.Tk()
root.title("Flashcard Learning App - Sprint 2")
root.geometry("420x380")

# Menu
menubar = tk.Menu(root)
filemenu = tk.Menu(menubar, tearoff=0)
filemenu.add_command(label="Save", command=save_to_file)
filemenu.add_command(label="Export...", command=export_cards)
filemenu.add_command(label="Import...", command=import_cards)
filemenu.add_separator()
filemenu.add_command(label="Exit", command=root.quit)
menubar.add_cascade(label="File", menu=filemenu)
helpmenu = tk.Menu(menubar, tearoff=0)
helpmenu.add_command(label="About", command=lambda: messagebox.showinfo("About", "Flashcard Learning App - Sprint 2\\nAuthor: Jitender (Vanshu)"))
menubar.add_cascade(label="Help", menu=helpmenu)
root.config(menu=menubar)

tk.Label(root, text="Flashcard Learning App", font=("Arial", 16)).pack(pady=12)

tk.Button(root, text="Add Flashcard", width=20, command=add_card).pack(pady=4)
tk.Button(root, text="View Flashcards", width=20, command=lambda: view_cards()).pack(pady=4)
tk.Button(root, text="Filter / Category", width=20, command=filter_cards).pack(pady=4)
tk.Button(root, text="Search", width=20, command=search_cards).pack(pady=4)
tk.Button(root, text="Start Quiz", width=20, command=start_quiz).pack(pady=4)
tk.Button(root, text="Summary", width=20, command=show_summary).pack(pady=4)
tk.Button(root, text="Import (JSON)", width=20, command=import_cards).pack(pady=4)
tk.Button(root, text="Exit", width=20, command=root.quit).pack(pady=6)

stat_label = tk.Label(root, text="", font=("Arial", 10))
stat_label.pack(pady=6)

# load data
flashcards = load_from_file()
current_index = 0
current_view = []

refresh_stats()

# Start GUI loop
if __name__ == "__main__":
    root.mainloop()