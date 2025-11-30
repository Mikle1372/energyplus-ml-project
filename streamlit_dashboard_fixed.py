import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
import os
from pathlib import Path

st.set_page_config(page_title="EnergyPlus ML Dashboard", layout="wide")

st.title("🏗️ EnergyPlus-ML Веб-Интерфейс")
st.markdown("### Управление симуляциями энергопотребления зданий")

# Секция 1: Обзор проекта
st.header("📊 Обзор проекта")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Готовые модели", "114", "IDF модели")
with col2:
    st.metric("Всего симуляций", "16", "запущено")
with col3:
    st.metric("Качественные данные", "15", "после очистки")
with col4:
    st.metric("ML модель", "Обучена", "готова к прогнозам")

# Секция 2: Просмотр данных
st.header("📈 Анализ данных")

data_file = "data/ml_energyplus_results_clean.csv"
if Path(data_file).exists():
    df = pd.read_csv(data_file)
    st.subheader(f"✅ Очищенные результаты симуляций ({len(df)} моделей)")
    st.dataframe(df, use_container_width=True)
    
    # Анализ данных
    if 'total_energy' in df.columns:
        # Графики
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Распределение энергопотребления")
            fig, ax = plt.subplots(figsize=(8, 4))
            
            # Конвертируем в ГДж для лучшей читаемости
            energy_gj = df['total_energy'] / 1e9
            ax.hist(energy_gj, bins=8, alpha=0.7, color='skyblue', edgecolor='black')
            ax.set_xlabel("Энергопотребление (ГДж)")
            ax.set_ylabel("Количество моделей")
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
        
        with col2:
            st.subheader("Топ-5 самых энергоемких моделей")
            top_models = df.nlargest(5, 'total_energy')[['model', 'total_energy']].copy()
            top_models['energy_gj'] = top_models['total_energy'] / 1e9
            top_models = top_models[['model', 'energy_gj']]
            
            fig, ax = plt.subplots(figsize=(8, 4))
            bars = ax.barh(top_models['model'], top_models['energy_gj'], 
                          color='lightcoral', alpha=0.7)
            ax.set_xlabel("Энергопотребление (ГДж)")
            ax.set_title("Самые энергоемкие модели")
            
            # Добавляем значения на столбцы
            for bar in bars:
                width = bar.get_width()
                ax.text(width, bar.get_y() + bar.get_height()/2, 
                       f'{width:.1f} ГДж', ha='left', va='center')
            
            plt.tight_layout()
            st.pyplot(fig)
        
        # Статистика
        st.subheader("📊 Статистика энергопотребления")
        col1, col2, col3, col4 = st.columns(4)
        
        energy_gj = df['total_energy'] / 1e9
        with col1:
            st.metric("Мин. энергия", f"{energy_gj.min():.1f} ГДж")
        with col2:
            st.metric("Макс. энергия", f"{energy_gj.max():.1f} ГДж")
        with col3:
            st.metric("Средняя", f"{energy_gj.mean():.1f} ГДж")
        with col4:
            st.metric("Всего моделей", len(df))
        
        # Информация об очистке данных
        st.info("""
        **ℹ️ Информация о данных:** 
        - Исключена тестовая модель 1ZoneUncontrolled_DD2009.idf (384 Дж - аномалия)
        - Осталось 15 качественных моделей для ML анализа
        - Диапазон: 6.1 ГДж - 203.7 ГДж
        """)
else:
    st.warning("Очищенные данные не найдены. Запустите симуляции сначала.")

# Секция 3: Информация о моделях
st.header("🏗️ Информация о моделях")

if Path("working_models").exists():
    model_files = list(Path("working_models").glob("*.idf"))
    if model_files:
        st.success(f"✅ Доступно {len(model_files)} готовых моделей EnergyPlus")
        
        # Показываем примеры моделей
        st.subheader("Примеры доступных моделей:")
        sample_models = [f.name for f in model_files[:10]]
        for model in sample_models:
            st.code(model, language=None)
        
        if len(model_files) > 10:
            st.info(f"... и еще {len(model_files) - 10} моделей")
    else:
        st.warning("В папке working_models нет IDF моделей")
else:
    st.warning("Папка working_models не найдена")

# Секция 4: Запуск симуляций
st.header("⚡ Управление симуляциями")

col1, col2 = st.columns(2)

with col1:
    if st.button("🔄 Запустить простые симуляции", use_container_width=True):
        with st.spinner("Запуск EnergyPlus симуляций..."):
            result = os.system("cd ~/energyplus-ml-project && python3 scripts/run_energyplus_simple.py")
            if result == 0:
                st.success("Симуляции успешно завершены!")
                st.rerun()
            else:
                st.error("Ошибка при запуске симуляций")

with col2:
    if st.button("📊 Обновить ML анализ", use_container_width=True):
        with st.spinner("Выполняется ML анализ..."):
            result = os.system("cd ~/energyplus-ml-project && python3 scripts/energyplus_ml_analysis_final.py")
            if result == 0:
                st.success("ML анализ завершен!")
                st.rerun()
            else:
                st.error("Ошибка ML анализа")

# Боковая панель
st.sidebar.markdown("## 🎯 Навигация")
st.sidebar.markdown("**Главная панель** - вы здесь")
st.sidebar.markdown("### 🔧 Инструменты")
if st.sidebar.button("Создать новые модели"):
    st.info("Функция создания моделей будет добавлена в следующей версии")
st.sidebar.markdown("### 🔄 Обновить страницу")
if st.sidebar.button("Обновить данные"):
    st.rerun()

st.markdown("---")
st.markdown("### 🚀 EnergyPlus-ML Project v1.3")
st.markdown("*С очищенными данными и улучшенной аналитикой*")
