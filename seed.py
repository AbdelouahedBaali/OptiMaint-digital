import sqlite3
import random
from datetime import datetime, timedelta

print("Connecting to database...")
conn = sqlite3.connect('optimaint_pro.sqlite')
c = conn.cursor()

# Core Tables
c.execute('''CREATE TABLE IF NOT EXISTS assets (id INTEGER PRIMARY KEY, name TEXT, category TEXT, status TEXT, next_pm_date TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY, asset_id INTEGER, type TEXT, date TEXT, duration_hrs REAL, cost REAL, tech_name TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS stock (id INTEGER PRIMARY KEY, part_name TEXT, quantity INTEGER, threshold INTEGER, unit_price REAL)''')
c.execute('''CREATE TABLE IF NOT EXISTS work_orders (id INTEGER PRIMARY KEY, asset_id INTEGER, description TEXT, priority TEXT, status TEXT, created_at TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, role TEXT)''')

# Clear old data if running again
c.execute("DELETE FROM assets"); c.execute("DELETE FROM logs"); c.execute("DELETE FROM stock"); c.execute("DELETE FROM work_orders"); c.execute("DELETE FROM users")

# Users
c.executemany("INSERT INTO users (username, password, role) VALUES (?,?,?)", [('admin', 'admin123', 'Manager'), ('tech', 'tech123', 'Technician'), ('log', 'log123', 'Logistics')])

# Assets (15 Machines)
assets_data = [
    ("Convoyeur Principal A", "Production", "Operational", 12), ("Convoyeur Secondaire B", "Production", "Operational", 20),
    ("Robot Emballage X1", "Packaging", "Operational", 30), ("Robot Emballage X2", "Packaging", "Down", 2),
    ("Unité CVC Centrale", "HVAC", "Operational", 45), ("Compresseur Air Haute Pression", "Utilities", "Operational", 15),
    ("Fraiseuse CNC Alpha", "Production", "Operational", 8), ("Tour Numérique Beta", "Production", "Under Maintenance", 5),
    ("Générateur Secours 1", "Utilities", "Operational", 90), ("Pompe Hydraulique A", "Utilities", "Operational", 12),
    ("Four Industriel 2000", "Production", "Operational", 25), ("Machine Étiquetage", "Packaging", "Operational", 14),
    ("Chariot Élévateur 1", "Facilities", "Operational", 30), ("Chariot Élévateur 2", "Facilities", "Operational", 30),
    ("Système Refroidissement Eau", "HVAC", "Operational", 60)
]
for a in assets_data:
    c.execute("INSERT INTO assets (name, category, status, next_pm_date) VALUES (?,?,?,?)", (a[0], a[1], a[2], (datetime.now() + timedelta(days=a[3])).strftime("%Y-%m-%d")))

# Stock (10 Items)
stock_data = [
    ("Roulements 50mm", 120, 20, 150.00), ("Huile Hydraulique (L)", 50, 20, 85.50), ("Courroie Transmission", 15, 5, 420.00),
    ("Capteur Optique", 8, 3, 1100.00), ("Câble Cuivre (M)", 500, 100, 15.00), ("Filtre Air Industriel", 45, 10, 250.00),
    ("Vanne Pression", 25, 5, 600.00), ("Moteur Électrique 5kW", 3, 1, 4500.00), ("Fusibles Haute Tension", 200, 50, 45.00),
    ("Lubrifiant Synthétique", 80, 15, 120.00)
]
for s in stock_data:
    c.execute("INSERT INTO stock (part_name, quantity, threshold, unit_price) VALUES (?,?,?,?)", s)

# Logs (250 Historical Events for AI & MTBF)
for _ in range(250):
    asset_id = random.randint(1, len(assets_data))
    m_type = random.choices(["Preventive (Scheduled)", "Corrective (Breakdown)"], weights=[30, 70])[0]
    log_date = (datetime.now() - timedelta(days=random.randint(1, 365))).strftime("%Y-%m-%d")
    duration = round(random.uniform(0.5, 8.0), 1)
    cost = round(random.uniform(100, 5000), 2)
    c.execute("INSERT INTO logs (asset_id, type, date, duration_hrs, cost, tech_name) VALUES (?,?,?,?,?,?)", (asset_id, m_type, log_date, duration, cost, "tech"))

conn.commit()
conn.close()
print("✅ HUGE Success! Database seeded with 250+ records.")