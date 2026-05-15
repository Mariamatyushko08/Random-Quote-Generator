import tkinter as tk
from tkinter import ttk, messagebox
import json
import random
import os
from datetime import datetime

class RandomQuoteGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("900x700")
        
        # Файл для сохранения данных
        self.data_file = "books_data.json"
        
        # Предопределённые цитаты
        self.quotes = [
            {"text": "Программирование — это искусство говорить машине, что делать.", "author": "Дональд Кнут", "theme": "Программирование"},
            {"text": "Простота — высшая форма сложности.", "author": "Леонардо да Винчи", "theme": "Философия"},
            {"text": "Код — это поэзия.", "author": "Неизвестный", "theme": "Программирование"},
            {"text": "Обучение — это сокровище, которое повсюду следует за тем, кто им обладает.", "author": "Али ибн Аби Талиб", "theme": "Образование"},
            {"text": "В простоте — сила.", "author": "Брюс Ли", "theme": "Философия"},
            {"text": "Python — это язык, который позволяет думать, а не бороться с синтаксисом.", "author": "Гвидо ван Россум", "theme": "Программирование"},
            {"text": "Знание — сила.", "author": "Фрэнсис Бэкон", "theme": "Образование"},
            {"text": "Сначала решите задачу, потом напишите код.", "author": "Джон Джонсон", "theme": "Программирование"},
        ]
        
        # История сгенерированных цитат
        self.history = []
        
        # Загружаем историю из файла
        self.load_history()
        
        self.setup_ui()
    
    def setup_ui(self):
        # === Верхняя панель: генерация цитаты ===
        top_frame = ttk.LabelFrame(self.root, text="Генератор цитат", padding=10)
        top_frame.pack(fill="x", padx=10, pady=5)
        
        # Поле отображения текущей цитаты
        self.quote_text = tk.Text(top_frame, height=4, wrap="word", font=("Arial", 12))
        self.quote_text.pack(fill="x", pady=5)
        self.quote_text.insert("1.0", "Нажмите кнопку для генерации случайной цитаты")
        self.quote_text.config(state="disabled")
        
        # Кнопка генерации
        self.generate_btn = ttk.Button(top_frame, text="🎲 Сгенерировать цитату", 
                                        command=self.generate_quote)
        self.generate_btn.pack(pady=5)
        
        # === Панель фильтрации ===
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация истории", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        # Фильтр по автору
        ttk.Label(filter_frame, text="По автору:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.author_filter = ttk.Combobox(filter_frame, state="readonly", width=30)
        self.author_filter.grid(row=0, column=1, padx=5, pady=5)
        self.author_filter.bind("<<ComboboxSelected>>", self.apply_filter)
        
        # Фильтр по теме
        ttk.Label(filter_frame, text="По теме:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.theme_filter = ttk.Combobox(filter_frame, state="readonly", width=30)
        self.theme_filter.grid(row=0, column=3, padx=5, pady=5)
        self.theme_filter.bind("<<ComboboxSelected>>", self.apply_filter)
        
        # Кнопка сброса фильтров
        self.reset_filter_btn = ttk.Button(filter_frame, text="Сбросить фильтры", 
                                            command=self.reset_filters)
        self.reset_filter_btn.grid(row=0, column=4, padx=10, pady=5)
        
        # === Панель добавления новой цитаты ===
        add_frame = ttk.LabelFrame(self.root, text="Добавить новую цитату", padding=10)
        add_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(add_frame, text="Текст:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.new_quote_text = ttk.Entry(add_frame, width=50)
        self.new_quote_text.grid(row=0, column=1, padx=5, pady=5, columnspan=3)
        
        ttk.Label(add_frame, text="Автор:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.new_quote_author = ttk.Entry(add_frame, width=30)
        self.new_quote_author.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        ttk.Label(add_frame, text="Тема:").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.new_quote_theme = ttk.Entry(add_frame, width=20)
        self.new_quote_theme.grid(row=1, column=3, padx=5, pady=5, sticky="w")
        
        self.add_quote_btn = ttk.Button(add_frame, text="Добавить цитату", 
                                         command=self.add_new_quote)
        self.add_quote_btn.grid(row=2, column=0, columnspan=4, pady=10)
        
        # === История цитат ===
        history_frame = ttk.LabelFrame(self.root, text="История сгенерированных цитат", padding=10)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Таблица истории
        columns = ("text", "author", "theme", "date")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=10)
        
        self.history_tree.heading("text", text="Текст цитаты")
        self.history_tree.heading("author", text="Автор")
        self.history_tree.heading("theme", text="Тема")
        self.history_tree.heading("date", text="Дата/время")
        
        self.history_tree.column("text", width=400)
        self.history_tree.column("author", width=150)
        self.history_tree.column("theme", width=100)
        self.history_tree.column("date", width=150)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        self.history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # === Нижняя панель: статистика ===
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(fill="x", padx=10, pady=5)
        
        self.stats_label = ttk.Label(bottom_frame, text="", font=("Arial", 9))
        self.stats_label.pack(side="left")
        
        # Кнопка очистки истории
        self.clear_history_btn = ttk.Button(bottom_frame, text="Очистить историю", 
                                             command=self.clear_history)
        self.clear_history_btn.pack(side="right")
        
        # Заполняем историю и обновляем фильтры
        self.update_history_display()
        self.update_filters()
    
    def generate_quote(self):
        """Генерирует случайную цитату и добавляет в историю"""
        if not self.quotes:
            messagebox.showwarning("Внимание", "Список цитат пуст!")
            return
        
        # Выбираем случайную цитату
        quote = random.choice(self.quotes)
        
        # Добавляем в историю с временной меткой
        history_item = {
            "text": quote["text"],
            "author": quote["author"],
            "theme": quote["theme"],
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.history.append(history_item)
        
        # Отображаем цитату
        self.quote_text.config(state="normal")
        self.quote_text.delete("1.0", "end")
        self.quote_text.insert("1.0", f'"{quote["text"]}"\n\n— {quote["author"]} ({quote["theme"]})')
        self.quote_text.config(state="disabled")
        
        # Обновляем отображение истории и сохраняем
        self.update_history_display()
        self.save_history()
        self.update_filters()
    
    def update_history_display(self, filtered_data=None):
        """Обновляет отображение истории"""
        # Очищаем таблицу
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        # Показываем данные (отфильтрованные или все)
        data = filtered_data if filtered_data is not None else self.history
        
        for item in data:
            self.history_tree.insert("", "end", values=(
                item["text"][:50] + "..." if len(item["text"]) > 50 else item["text"],
                item["author"],
                item["theme"],
                item["date"]
            ))
        
        # Обновляем статистику
        total = len(self.history)
        shown = len(data)
        self.stats_label.config(text=f"Всего цитат: {total} | Показано: {shown}")
    
    def update_filters(self):
        """Обновляет списки фильтров"""
        # Получаем уникальных авторов и темы
        authors = sorted(set(item["author"] for item in self.history))
        themes = sorted(set(item["theme"] for item in self.history))
        
        # Обновляем комбобоксы
        self.author_filter["values"] = ["Все авторы"] + authors
        self.theme_filter["values"] = ["Все темы"] + themes
        
        # Сбрасываем выбор
        self.author_filter.set("Все авторы")
        self.theme_filter.set("Все темы")
    
    def apply_filter(self, event=None):
        """Применяет фильтрацию"""
        author = self.author_filter.get()
        theme = self.theme_filter.get()
        
        filtered = self.history.copy()
        
        # Фильтруем по автору
        if author != "Все авторы":
            filtered = [item for item in filtered if item["author"] == author]
        
        # Фильтруем по теме
        if theme != "Все темы":
            filtered = [item for item in filtered if item["theme"] == theme]
        
        self.update_history_display(filtered)
    
    def reset_filters(self):
        """Сбрасывает фильтры"""
        self.author_filter.set("Все авторы")
        self.theme_filter.set("Все темы")
        self.update_history_display()
    
    def add_new_quote(self):
        """Добавляет новую цитату в список"""
        text = self.new_quote_text.get().strip()
        author = self.new_quote_author.get().strip()
        theme = self.new_quote_theme.get().strip()
        
        # Проверяем корректность ввода (валидация)
        if not text:
            messagebox.showerror("Ошибка", "Поле 'Текст' не может быть пустым!")
            return
        
        if not author:
            messagebox.showerror("Ошибка", "Поле 'Автор' не может быть пустым!")
            return
        
        if not theme:
            messagebox.showerror("Ошибка", "Поле 'Тема' не может быть пустым!")
            return
        
        # Добавляем цитату
        new_quote = {
            "text": text,
            "author": author,
            "theme": theme
        }
        self.quotes.append(new_quote)
        
        # Очищаем поля
        self.new_quote_text.delete(0, "end")
        self.new_quote_author.delete(0, "end")
        self.new_quote_theme.delete(0, "end")
        
        messagebox.showinfo("Успех", f"Цитата добавлена!\nВсего цитат: {len(self.quotes)}")
    
    def save_history(self):
        """Сохраняет историю в JSON файл"""
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить историю:\n{e}")
    
    def load_history(self):
        """Загружает историю из JSON файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
            except Exception as e:
                messagebox.showwarning("Ошибка загрузки", f"Не удалось загрузить историю:\n{e}")
                self.history = []
    
    def clear_history(self):
        """Очищает историю"""
        if messagebox.askyesno("Подтверждение", "Очистить всю историю?"):
            self.history = []
            self.update_history_display()
            self.save_history()
            self.update_filters()

def main():
    root = tk.Tk()
    app = RandomQuoteGenerator(root)
    root.mainloop()

if __name__ == "__main__":
    main()