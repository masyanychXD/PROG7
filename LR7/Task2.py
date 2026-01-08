import numpy as np
from scipy.optimize import linprog
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

# Целевая функция: минимизировать транспортные расходы
c = [8, 6, 10, 9, 7, 5]  # [x11, x12, x13, x21, x22, x23]

# Ограничения-равенства A_eq @ x = b_eq
A_eq = [
    [1, 1, 1, 0, 0, 0],  # Склад 1: x11 + x12 + x13 = 150
    [0, 0, 0, 1, 1, 1],  # Склад 2: x21 + x22 + x23 = 250
    [1, 0, 0, 1, 0, 0],  # База Альфа: x11 + x21 = 120
    [0, 1, 0, 0, 1, 0],  # База Бета: x12 + x22 = 180
    [0, 0, 1, 0, 0, 1]   # База Гамма: x13 + x23 = 100
]
b_eq = [150, 250, 120, 180, 100]

# Границы переменных (все >= 0)
bounds = [(0, None) for _ in range(6)]

# Решение задачи
result = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method='highs')

# Вывод результатов
print("=== Транспортная задача снабжения военных баз ===")
print(f"Статус: {result.message}")
print("\nОптимальный план перевозок:")
print(f"x11 (Склад1 → Альфа): {result.x[0]:.0f} тонн")
print(f"x12 (Склад1 → Бета):  {result.x[1]:.0f} тонн")
print(f"x13 (Склад1 → Гамма): {result.x[2]:.0f} тонн")
print(f"x21 (Склад2 → Альфа): {result.x[3]:.0f} тонн")
print(f"x22 (Склад2 → Бета):  {result.x[4]:.0f} тонн")
print(f"x23 (Склад2 → Гамма): {result.x[5]:.0f} тонн")
print(f"\nМинимальная стоимость транспортировки: {result.fun:.0f} усл. ед.")

fig, ax = plt.subplots(figsize=(14, 10))

# Координаты узлов
warehouses = {'Склад 1': (2, 8), 'Склад 2': (2, 3)}
bases = {'Альфа': (10, 10), 'Бета': (10, 5.5), 'Гамма': (10, 1)}

# Рисуем склады (прямоугольники)
for name, (x, y) in warehouses.items():
    ax.add_patch(FancyBboxPatch((x-1, y-0.5), 2, 1, boxstyle="round,pad=0.1", 
                 edgecolor='black', facecolor='lightblue', linewidth=2))
    ax.text(x, y, name, ha='center', va='center', fontsize=12, fontweight='bold')
    # Подписи запасов
    ax.text(x, y-1, f'Запас: {150 if name=="Склад 1" else 250} т', 
            ha='center', va='center', fontsize=10)

# Рисуем базы (прямоугольники)
base_demands = {'Альфа': 120, 'Бета': 180, 'Гамма': 100}
for name, (x, y) in bases.items():
    ax.add_patch(FancyBboxPatch((x-1, y-0.5), 2, 1, boxstyle="round,pad=0.1",
                 edgecolor='black', facecolor='lightgreen', linewidth=2))
    ax.text(x, y, f'База {name}', ha='center', va='center', fontsize=12, fontweight='bold')
    # Подписи потребностей
    ax.text(x, y-1, f'Потребность: {base_demands[name]} т', 
            ha='center', va='center', fontsize=10)

# Оптимальные потоки (на основе результата)
flows = [
    ('Склад 1', 'Альфа', result.x[0], 8),
    ('Склад 1', 'Бета', result.x[1], 6),
    ('Склад 1', 'Гамма', result.x[2], 10),
    ('Склад 2', 'Альфа', result.x[3], 9),
    ('Склад 2', 'Бета', result.x[4], 7),
    ('Склад 2', 'Гамма', result.x[5], 5)
]

# Рисуем потоки (стрелки)
for flow in flows:
    start_name, end_name, volume, cost = flow
    if volume > 0:
        start_pos = warehouses[start_name] if start_name in warehouses else bases[start_name]
        end_pos = warehouses[end_name] if end_name in warehouses else bases[end_name]
        
        # Толщина стрелки пропорциональна объёму
        linewidth = 1 + volume / 50
        
        arrow = FancyArrowPatch(
            start_pos, end_pos, 
            arrowstyle='->', 
            mutation_scale=20, 
            linewidth=linewidth, 
            color='red', 
            alpha=0.7
        )
        ax.add_patch(arrow)
        
        # Подпись объёма и стоимости
        mid_x = (start_pos[0] + end_pos[0]) / 2
        mid_y = (start_pos[1] + end_pos[1]) / 2
        ax.text(mid_x, mid_y, f'{volume:.0f} т\n({cost} ед./т)', 
                ha='center', va='center', fontsize=9, 
                bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.5))

ax.set_xlim(0, 12)
ax.set_ylim(0, 12)
ax.set_aspect('equal')
ax.axis('off')
ax.set_title('Оптимальный план снабжения военных баз', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.show()