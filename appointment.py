
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os


# Файл для хранения записей
DATA_FILE = "appointments.json"

# Рабочее время клиники
WORK_START = 9
WORK_END = 18

# Список врачей
DOCTORS = [
    "Терапевт",
    "Стоматолог",
    "Кардиолог",
    "Невролог"
]

appointments = []


# Загрузка записей из файла
def load_appointments():
    global appointments

    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                appointments = json.load(file)
        except (json.JSONDecodeError, OSError):
            appointments = []
    else:
        appointments = []


# Сохранение записей в файл
def save_appointments():
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(
            appointments,
            file,
            ensure_ascii=False,
            indent=4
        )


# Проверка даты и времени
def check_appointment_time(date, time):
    try:
        appointment_date = datetime.strptime(date, "%Y-%m-%d")
        appointment_time = int(time)

        if appointment_date.date() < datetime.now().date():
            return False, "Нельзя записаться на прошедшую дату!"

        if appointment_time < WORK_START or appointment_time >= WORK_END:
            return False, "Клиника работает с 09:00 до 18:00!"

        return True, ""

    except ValueError:
        return False, "Проверьте формат даты и времени!"


# Добавление записи
def add_appointment():
    name = name_entry.get().strip()
    phone = phone_entry.get().strip()
    doctor = doctor_box.get()
    date = date_entry.get().strip()
    time = time_entry.get().strip()

    if not name or not phone or not doctor or not date or not time:
        messagebox.showwarning(
            "Внимание",
            "Заполните все поля!"
        )
        return

    if not phone.isdigit() or len(phone) < 7:
        messagebox.showerror(
            "Ошибка",
            "Введите корректный номер телефона!"
        )
        return

    valid, error = check_appointment_time(date, time)

    if not valid:
        messagebox.showerror("Ошибка", error)
        return

    # Проверка занятого времени у выбранного врача
    for appointment in appointments:
        if (
            appointment["doctor"] == doctor
            and appointment["date"] == date
            and appointment["time"] == time
        ):
            messagebox.showerror(
                "Ошибка",
                "У этого врача уже есть запись на выбранное время!"
            )
            return

    new_appointment = {
        "name": name,
        "phone": phone,
        "doctor": doctor,
        "date": date,
        "time": time
    }

    appointments.append(new_appointment)

    save_appointments()
    update_table()
    clear_fields()

    messagebox.showinfo(
        "Успешно",
        f"Пациент {name} записан к врачу {doctor}!"
    )


# Обновление таблицы
def update_table():
    for item in table.get_children():
        table.delete(item)

    search_text = search_entry.get().strip().lower()

    for index, appointment in enumerate(appointments):
        if (
            search_text in appointment["name"].lower()
            or search_text in appointment["phone"].lower()
        ):
            table.insert(
                "",
                tk.END,
                iid=str(index),
                values=(
                    appointment["name"],
                    appointment["phone"],
                    appointment["doctor"],
                    appointment["date"],
                    appointment["time"] + ":00"
                )
            )

    count_label.config(
        text=f"Всего записей: {len(appointments)}"
    )


# Поиск пациента
def search_appointment():
    update_table()


# Отмена записи
def delete_appointment():
    selected = table.selection()

    if not selected:
        messagebox.showwarning(
            "Внимание",
            "Сначала выберите запись в таблице!"
        )
        return

    index = int(selected[0])
    patient_name = appointments[index]["name"]

    answer = messagebox.askyesno(
        "Подтверждение",
        f"Отменить запись пациента {patient_name}?"
    )

    if answer:
        appointments.pop(index)
        save_appointments()
        update_table()

        messagebox.showinfo(
            "Готово",
            "Запись успешно отменена!"
        )


# Очистка полей
def clear_fields():
    name_entry.delete(0, tk.END)
    phone_entry.delete(0, tk.END)
    date_entry.delete(0, tk.END)
    time_entry.delete(0, tk.END)
    doctor_box.set("")


# Главное окно
window = tk.Tk()
window.title("ClinicBooking - Система записи")
window.geometry("950x650")
window.minsize(850, 600)

# Заголовок
title = tk.Label(
    window,
    text="CLINIC BOOKING",
    font=("Arial", 22, "bold")
)
title.pack(pady=10)

subtitle = tk.Label(
    window,
    text="Система управления записями пациентов",
    font=("Arial", 11)
)
subtitle.pack()

# Форма записи
form = tk.LabelFrame(
    window,
    text="Новая запись",
    padx=15,
    pady=10
)
form.pack(fill="x", padx=20, pady=15)

tk.Label(form, text="Имя пациента:").grid(
    row=0, column=0, sticky="w", pady=5
)
name_entry = tk.Entry(form, width=25)
name_entry.grid(row=0, column=1, padx=10)

tk.Label(form, text="Телефон:").grid(
    row=0, column=2, sticky="w", pady=5
)
phone_entry = tk.Entry(form, width=25)
phone_entry.grid(row=0, column=3, padx=10)

tk.Label(form, text="Врач:").grid(
    row=1, column=0, sticky="w", pady=5
)
doctor_box = ttk.Combobox(
    form,
    values=DOCTORS,
    state="readonly",
    width=22
)
doctor_box.grid(row=1, column=1, padx=10)

tk.Label(form, text="Дата (ГГГГ-ММ-ДД):").grid(
    row=1, column=2, sticky="w", pady=5
)
date_entry = tk.Entry(form, width=25)
date_entry.grid(row=1, column=3, padx=10)

tk.Label(form, text="Время (09-17):").grid(
    row=2, column=0, sticky="w", pady=5
)
time_entry = tk.Entry(form, width=25)
time_entry.grid(row=2, column=1, padx=10)

# Кнопки
button_frame = tk.Frame(window)
button_frame.pack(pady=5)

tk.Button(
    button_frame,
    text="Добавить запись",
    width=18,
    command=add_appointment
).grid(row=0, column=0, padx=5)

tk.Button(
    button_frame,
    text="Очистить поля",
    width=18,
    command=clear_fields
).grid(row=0, column=1, padx=5)

tk.Button(
    button_frame,
    text="Отменить запись",
    width=18,
    command=delete_appointment
).grid(row=0, column=2, padx=5)

# Поиск
search_frame = tk.LabelFrame(
    window,
    text="Поиск пациента",
    padx=10,
    pady=10
)
search_frame.pack(fill="x", padx=20, pady=10)

search_entry = tk.Entry(search_frame, width=35)
search_entry.pack(side="left", padx=5)

tk.Button(
    search_frame,
    text="Найти",
    command=search_appointment
).pack(side="left", padx=5)

tk.Button(
    search_frame,
    text="Показать все",
    command=lambda: (
        search_entry.delete(0, tk.END),
        update_table()
    )
).pack(side="left", padx=5)

# Таблица записей
table_frame = tk.LabelFrame(
    window,
    text="Список записей",
    padx=10,
    pady=10
)
table_frame.pack(fill="both", expand=True, padx=20, pady=10)

columns = (
    "name",
    "phone",
    "doctor",
    "date",
    "time"
)

table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=12
)

table.heading("name", text="Пациент")
table.heading("phone", text="Телефон")
table.heading("doctor", text="Врач")
table.heading("date", text="Дата")
table.heading("time", text="Время")

table.column("name", width=150)
table.column("phone", width=130)
table.column("doctor", width=150)
table.column("date", width=120)
table.column("time", width=100)

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=table.yview
)
table.configure(yscrollcommand=scrollbar.set)

table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Счётчик
count_label = tk.Label(
    window,
    text="Всего записей: 0",
    font=("Arial", 11, "bold")
)
count_label.pack(pady=5)

# Запуск
load_appointments()
update_table()

window.mainloop()
