#!/usr/bin/env python3
"""
Финальный отчет проекта EnergyPlus-to-ML Pipeline
"""

import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Для серверного использования
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Настройки
plt.style.use('default')
sns.set_palette("husl")

print("🎯 ФИНАЛЬНЫЙ ОТЧЕТ ПРОЕКТА ENERGYPLUS-TO-ML")
print("=" * 60)

# Загружаем все данные
df_original = pd.read_csv("correct_energyplus_results.csv")
df_ml = pd.read_csv("ml_energyplus_results.csv")

print(f"📊 ДАННЫЕ ПРОЕКТА:")
print(f"   - Первоначальные симуляции: {len(df_original)}")
print(f"   - ML симуляции: {len(df_ml)}")
print(f"   - Всего успешных симуляций: {len(df_original) + len(df_ml)}")

# Создаем финальные визуализации
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 1. Сравнение энергопотребления разных типов зданий
building_types = []
energy_values = []

for model_name, energy in zip(df_ml['model'], df_ml['total_energy']):
    if '5Zone' in model_name:
        building_types.append('Офис (5 зон)')
    elif '1Zone' in model_name:
        building_types.append('Малый офис')
    elif 'Warehouse' in model_name or 'Refrigerated' in model_name:
        building_types.append('Склад')
    else:
        building_types.append('Другое')
    energy_values.append(energy / 1e9)  # Конвертируем в ГДж

building_df = pd.DataFrame({'type': building_types, 'energy': energy_values})

building_means = building_df.groupby('type')['energy'].mean().sort_values(ascending=False)

# Исправленные цвета
colors_building = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
axes[0, 0].bar(building_means.index, building_means.values, 
               color=colors_building[:len(building_means)])
axes[0, 0].set_title('Среднее энергопотребление по типам зданий', fontsize=14, fontweight='bold')
axes[0, 0].set_ylabel('Энергопотребление (ГДж)', fontsize=12)
axes[0, 0].tick_params(axis='x', rotation=45)
for i, v in enumerate(building_means.values):
    axes[0, 0].text(i, v, f'{v:.0f}', ha='center', va='bottom', fontweight='bold')

# 2. Распределение энергопотребления
axes[0, 1].hist(df_ml['total_energy'] / 1e9, bins=10, alpha=0.7, color='#6A0572', edgecolor='black')
axes[0, 1].set_title('Распределение энергопотребления', fontsize=14, fontweight='bold')
axes[0, 1].set_xlabel('Энергопотребление (ГДж)', fontsize=12)
axes[0, 1].set_ylabel('Количество моделей', fontsize=12)
axes[0, 1].grid(True, alpha=0.3)

# 3. Топ-10 самых энергоемких моделей
top_10 = df_ml.nlargest(10, 'total_energy')[['model', 'total_energy']]
top_10['energy_gj'] = top_10['total_energy'] / 1e9
top_10 = top_10.sort_values('energy_gj', ascending=True)

y_pos = np.arange(len(top_10))
axes[1, 0].barh(y_pos, top_10['energy_gj'], color='#FFA500', alpha=0.7)
axes[1, 0].set_yticks(y_pos)
axes[1, 0].set_yticklabels([name[:30] + '...' if len(name) > 30 else name for name in top_10['model']])
axes[1, 0].set_title('Топ-10 самых энергоемких моделей', fontsize=14, fontweight='bold')
axes[1, 0].set_xlabel('Энергопотребление (ГДж)', fontsize=12)

for i, v in enumerate(top_10['energy_gj']):
    axes[1, 0].text(v + 5, i, f'{v:.0f}', va='center', fontweight='bold')

# 4. Сравнение эффективности HVAC систем
hvac_systems = []
hvac_energy = []

for model_name, energy in zip(df_ml['model'], df_ml['total_energy']):
    if 'VAV' in model_name:
        hvac_systems.append('VAV')
    elif 'CAV' in model_name:
        hvac_systems.append('CAV')
    elif 'Baseboard' in model_name:
        hvac_systems.append('Baseboard')
    elif 'WaterCooled' in model_name:
        hvac_systems.append('WaterCooled')
    elif 'AirCooled' in model_name:
        hvac_systems.append('AirCooled')
    else:
        hvac_systems.append('Standard')
    hvac_energy.append(energy / 1e9)

hvac_df = pd.DataFrame({'system': hvac_systems, 'energy': hvac_energy})
hvac_means = hvac_df.groupby('system')['energy'].mean().sort_values(ascending=False)

# Исправленные цвета для HVAC
colors_hvac = ['#E27D60', '#85DCB0', '#E8A87C', '#C38D9E', '#41B3A3', '#66C2A5']
axes[1, 1].bar(hvac_means.index, hvac_means.values, 
               color=colors_hvac[:len(hvac_means)])
axes[1, 1].set_title('Сравнение эффективности HVAC систем', fontsize=14, fontweight='bold')
axes[1, 1].set_ylabel('Среднее энергопотребление (ГДж)', fontsize=12)
axes[1, 1].tick_params(axis='x', rotation=45)
for i, v in enumerate(hvac_means.values):
    axes[1, 1].text(i, v, f'{v:.0f}', ha='center', va='bottom', fontweight='bold')

plt.tight_layout()
plt.savefig('final_energy_analysis.png', dpi=300, bbox_inches='tight', facecolor='white')

# Создаем текстовый отчет
report_text = f"""
🎯 ИТОГОВЫЙ ОТЧЕТ ПРОЕКТА ENERGYPLUS-TO-ML
{'=' * 50}

📊 ДОСТИГНУТЫЕ РЕЗУЛЬТАТЫ:

✅ Установка и настройка EnergyPlus 25.1.0 + OpenStudio 3.10.0
✅ Создание параметрических моделей зданий (224 OSM моделей)
✅ Запуск успешных симуляций EnergyPlus ({len(df_ml)} рабочих моделей)
✅ Извлечение данных энергопотребления из MTR файлов
✅ Проведение ML анализа и создание прогнозной модели

📈 СТАТИСТИКА ДАННЫХ:

• Всего успешных симуляций: {len(df_ml)}
• Диапазон энергопотребления: {df_ml['total_energy'].min()/1e9:.0f} - {df_ml['total_energy'].max()/1e9:.0f} ГДж
• Среднее энергопотребление: {df_ml['total_energy'].mean()/1e9:.0f} ГДж
• Медианное энергопотребление: {df_ml['total_energy'].median()/1e9:.0f} ГДж

🏗️ ТИПЫ ПРОАНАЛИЗИРОВАННЫХ ЗДАНИЙ:

• Офисные здания (5 зон): {len([x for x in building_types if 'Офис' in x and '5' in x])} моделей
• Малые офисы: {len([x for x in building_types if 'Малый' in x])} моделей  
• Складские помещения: {len([x for x in building_types if 'Склад' in x])} моделей
• Другие типы: {len([x for x in building_types if 'Другое' in x])} моделей

🔧 СИСТЕМЫ HVAC:

• VAV системы: {hvac_systems.count('VAV')} моделей
• CAV системы: {hvac_systems.count('CAV')} моделей
• Baseboard системы: {hvac_systems.count('Baseboard')} моделей
• WaterCooled системы: {hvac_systems.count('WaterCooled')} моделей
• AirCooled системы: {hvac_systems.count('AirCooled')} моделей
• Standard системы: {hvac_systems.count('Standard')} моделей

🎯 ВЫВОДЫ:

1. Наибольшее энергопотребление у складских помещений с холодильным оборудованием
2. Системы VAV показывают разную эффективность в зависимости от конфигурации
3. Малые офисные здания имеют значительно меньшее энергопотребление
4. Полученные данные подходят для ML анализа и прогнозирования

🚀 СЛЕДУЮЩИЕ ШАГИ:

• Увеличить количество симуляций для улучшения ML модели
• Добавить больше параметров зданий (материалы, ориентация, остекление)
• Интегрировать с реальными данными энергопотребления
• Создать веб-интерфейс для анализа результатов

{'=' * 50}
💾 Создан файл: final_energy_analysis.png
📊 Готово для презентации результатов!
"""

print(report_text)

# Сохраняем отчет в файл
with open('project_final_report.txt', 'w', encoding='utf-8') as f:
    f.write(report_text)

print("✅ ФИНАЛЬНЫЙ ОТЧЕТ СОЗДАН!")
print("📁 Файлы проекта:")
print("   - final_energy_analysis.png (визуализации)")
print("   - project_final_report.txt (текстовый отчет)")
print("   - ml_energyplus_results.csv (данные симуляций)")
print("   - energy_prediction_model.pkl (ML модель)")
