import numpy as np
from scipy.optimize import linprog
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon


# Целевая функция (для максимизации прибыли нужно минимизировать -P)
c = [-8000, -12000]  # Коэффициенты для минимизации -прибыли

# Ограничения-неравенства A_ub @ x <= b_ub
A_ub = [
    [2, 3],   # процессорное время
    [4, 6],   # оперативная память
    [1, 2]    # аккумуляторы
]
b_ub = [240, 480, 150]

# Границы переменных
bounds = [(0, None), (0, None)]  # x_1 >= 0, x_2 >= 0

# Решение задачи
result = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method='highs')

# Вывод результатов
print("=== Задача оптимизации производства электроники ===")
print(f"Статус: {result.message}")
print(f"Оптимальное количество смартфонов: {result.x[0]:.0f}")
print(f"Оптимальное количество планшетов: {result.x[1]:.0f}")
print(f"Максимальная прибыль: {-result.fun:.0f} руб.")
print(f"Теневые цены (множители Лагранжа): {result.dual}")

# Визуализация
fig, ax = plt.subplots(figsize=(10, 8))

# Диапазон значений
x1 = np.linspace(0, 150, 400)

# Границы ограничений (выразите x_2 через x_1)
x2_constraint1 = (240 - 2*x1) / 3  # процессорное время: 2x1 + 3x2 <= 240
x2_constraint2 = (480 - 4*x1) / 6  # память: 4x1 + 6x2 <= 480
x2_constraint3 = (150 - x1) / 2    # аккумуляторы: x1 + 2x2 <= 150

# Построение прямых ограничений
ax.plot(x1, x2_constraint1, label='Процессорное время (2x₁ + 3x₂ ≤ 240)', linewidth=2, color='blue')
ax.plot(x1, x2_constraint2, label='Оперативная память (4x₁ + 6x₂ ≤ 480)', linewidth=2, color='green')
ax.plot(x1, x2_constraint3, label='Аккумуляторы (x₁ + 2x₂ ≤ 150)', linewidth=2, color='red')

# Определим вершины допустимой области
vertices = [
    (0, 0),
    (0, 75),  # пересечение x2_constraint3 с осью x1=0
    (30, 60), # пересечение x2_constraint1 и x2_constraint3
    (120, 0)  # пересечение x2_constraint1 с осью x2=0
]

poly = Polygon(vertices, alpha=0.2, color='gray', label='Допустимая область')
ax.add_patch(poly)

# Оптимальная точка (из решения)
optimal_x1 = result.x[0]
optimal_x2 = result.x[1]
ax.plot(optimal_x1, optimal_x2, 'ro', markersize=10, label=f'Оптимум ({optimal_x1:.0f}, {optimal_x2:.0f})')

# Линии уровня целевой функции (изопрофиты)
for profit in [400000, 800000, 960000]:
    x2_isoprofit = (profit - 8000*x1) / 12000
    ax.plot(x1, x2_isoprofit, '--', alpha=0.5, label=f'Прибыль {profit/1000:.0f} тыс. руб.')

ax.set_xlabel('x₁ (смартфоны)', fontsize=12)
ax.set_ylabel('x₂ (планшеты)', fontsize=12)
ax.set_title('Задача оптимизации производства: Геометрическое представление', fontsize=14)
ax.set_xlim(0, 150)
ax.set_ylim(0, 150)
ax.legend(loc='upper right')
ax.grid(True, alpha=0.3)
plt.show()