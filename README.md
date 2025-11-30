# 🏗️ EnergyPlus-to-ML Pipeline

Проект для автоматического моделирования энергопотребления зданий с использованием EnergyPlus и машинного обучения.

## 📊 Результаты проекта

### Достигнутые результаты:
- ✅ **EnergyPlus 25.1.0 + OpenStudio 3.10.0** - настроены в Linux CLI
- ✅ **224 параметрические модели** зданий созданы автоматически
- ✅ **16 успешных симуляций** с реальными данными энергопотребления
- ✅ **ML модель** для прогнозирования энергопотребления
- ✅ **Готовые визуализации и отчеты**

### Структура проекта:

    energyplus-ml-project/
    ├── scripts/ # Рабочие скрипты пайплайна
    ├── data/ # Результаты симуляций
    ├── models/ # Обученная ML модель
    ├── visualizations/ # Графики анализа
    ├── reports/ # Отчеты и дашборд
    ├── working_models/ # 114 готовых IDF моделей
    └── building_models/ # 224 параметрических OSM моделей

## 🚀 Быстрый старт

### Запуск симуляций:
```bash
python3 scripts/run_energyplus_simple.py

ML анализ:
bash

python3 scripts/energyplus_ml_analysis_final.py

Просмотр результатов:
bash

xdg-open reports/results_dashboard.html

📈 Примеры данных

Диапазон энергопотребления: от 384 Дж до 203 ГДж

Анализированные системы HVAC:

    VAV системы

    CAV системы

    Baseboard системы

    WaterCooled системы

    AirCooled системы

🔧 Требования

    Python 3.8+

    EnergyPlus 25.1.0

    OpenStudio 3.10.0

    Установленные зависимости из requirements.txt

📄 Лицензия

MIT License

