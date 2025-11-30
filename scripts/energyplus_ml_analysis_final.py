#!/usr/bin/env python3
"""
ML анализ реальных данных EnergyPlus
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

# Настройка стиля графиков
plt.style.use('default')
sns.set_palette("husl")

def load_and_prepare_data():
    """Загружает и подготавливает данные для ML"""
    
    print("📊 ЗАГРУЗКА ДАННЫХ ДЛЯ ML АНАЛИЗА")
    
    # Загружаем результаты симуляций
    df = pd.read_csv("correct_energyplus_results.csv")
    
    print(f"Загружено записей: {len(df)}")
    print("\nПервые 5 записей:")
    print(df.head())
    
    # Извлекаем признаки из названий моделей
    def extract_features(model_name):
        features = {}
        
        # Тип здания
        if 'RefrigeratedWarehouse' in model_name:
            features['building_type'] = 'Warehouse'
            features['zones'] = 1
            features['has_cooling'] = 1
        elif '5Zone' in model_name:
            features['building_type'] = 'Office'
            features['zones'] = 5
            features['has_cooling'] = 1
        elif '1Zone' in model_name:
            features['building_type'] = 'SmallOffice'
            features['zones'] = 1
            features['has_cooling'] = 0
        else:
            features['building_type'] = 'Other'
            features['zones'] = 1
            features['has_cooling'] = 0
        
        # Система HVAC
        if 'CAV' in model_name:
            features['hvac_system'] = 'CAV'
        elif 'VAV' in model_name:
            features['hvac_system'] = 'VAV'
        elif 'Baseboard' in model_name:
            features['hvac_system'] = 'Baseboard'
        else:
            features['hvac_system'] = 'Standard'
        
        # Дополнительные системы
        features['has_daylighting'] = 1 if 'Daylighting' in model_name else 0
        features['has_ice_storage'] = 1 if 'IceStorage' in model_name else 0
        features['has_pumps'] = 1 if 'Pumps' in model_name else 0
        
        return features
    
    # Применяем извлечение признаков
    features_list = []
    for model in df['model']:
        features_list.append(extract_features(model))
    
    features_df = pd.DataFrame(features_list)
    
    # Объединяем с исходными данными
    ml_df = pd.concat([df, features_df], axis=1)
    
    # Кодируем категориальные признаки
    le_building = LabelEncoder()
    le_hvac = LabelEncoder()
    
    ml_df['building_type_encoded'] = le_building.fit_transform(ml_df['building_type'])
    ml_df['hvac_system_encoded'] = le_hvac.fit_transform(ml_df['hvac_system'])
    
    print(f"\n📈 ПРИЗНАКИ ДЛЯ ML:")
    print(ml_df[['building_type', 'zones', 'hvac_system', 'has_cooling', 'total_energy']].head())
    
    return ml_df, le_building, le_hvac

def exploratory_analysis(df):
    """Проводит разведочный анализ данных"""
    
    print("\n🔍 РАЗВЕДОЧНЫЙ АНАЛИЗ ДАННЫХ")
    
    # Основная статистика
    print("📊 Статистика энергопотребления:")
    print(df['total_energy'].describe())
    
    # Визуализации
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Распределение энергопотребления
    axes[0, 0].hist(df['total_energy'] / 1e9, bins=20, alpha=0.7, color='skyblue')
    axes[0, 0].set_xlabel('Энергопотребление (ГДж)')
    axes[0, 0].set_ylabel('Количество моделей')
    axes[0, 0].set_title('Распределение энергопотребления')
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Энергопотребление по типам зданий
    building_energy = df.groupby('building_type')['total_energy'].mean() / 1e9
    axes[0, 1].bar(building_energy.index, building_energy.values, color='lightcoral')
    axes[0, 1].set_xlabel('Тип здания')
    axes[0, 1].set_ylabel('Среднее энергопотребление (ГДж)')
    axes[0, 1].set_title('Энергопотребление по типам зданий')
    axes[0, 1].tick_params(axis='x', rotation=45)
    
    # 3. Энергопотребление по количеству зон
    zone_energy = df.groupby('zones')['total_energy'].mean() / 1e9
    axes[1, 0].bar(zone_energy.index, zone_energy.values, color='lightgreen')
    axes[1, 0].set_xlabel('Количество зон')
    axes[1, 0].set_ylabel('Среднее энергопотребление (ГДж)')
    axes[1, 0].set_title('Энергопотребление по количеству зон')
    
    # 4. Влияние систем охлаждения
    cooling_energy = df.groupby('has_cooling')['total_energy'].mean() / 1e9
    axes[1, 1].bar(['Без охлаждения', 'С охлаждением'], cooling_energy.values, color='gold')
    axes[1, 1].set_xlabel('Наличие системы охлаждения')
    axes[1, 1].set_ylabel('Среднее энергопотребление (ГДж)')
    axes[1, 1].set_title('Влияние системы охлаждения')
    
    plt.tight_layout()
    plt.savefig('energy_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Матрица корреляций
    numeric_cols = ['total_energy', 'zones', 'has_cooling', 'has_daylighting', 
                   'has_ice_storage', 'has_pumps', 'building_type_encoded', 'hvac_system_encoded']
    
    corr_matrix = df[numeric_cols].corr()
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0,
                square=True, fmt='.2f', cbar_kws={'shrink': .8})
    plt.title('Матрица корреляций признаков')
    plt.tight_layout()
    plt.savefig('correlation_matrix.png', dpi=300, bbox_inches='tight')
    plt.show()

def train_ml_model(df):
    """Обучает ML модель для прогнозирования энергопотребления"""
    
    print("\n🤖 ОБУЧЕНИЕ ML МОДЕЛИ")
    
    # Признаки для модели
    feature_cols = ['zones', 'has_cooling', 'has_daylighting', 'has_ice_storage', 
                   'has_pumps', 'building_type_encoded', 'hvac_system_encoded']
    
    X = df[feature_cols]
    y = df['total_energy']
    
    print(f"Признаки: {feature_cols}")
    print(f"Размерность X: {X.shape}")
    
    # Разделяем на обучающую и тестовую выборки
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    
    # Обучаем модель
    model = RandomForestRegressor(n_estimators=100, random_state=42, max_depth=5)
    model.fit(X_train, y_train)
    
    # Прогнозируем
    y_pred = model.predict(X_test)
    
    # Оцениваем модель
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"📊 МЕТРИКИ МОДЕЛИ:")
    print(f"MAE (Средняя абсолютная ошибка): {mae:.2f}")
    print(f"R² (Коэффициент детерминации): {r2:.4f}")
    
    # Важность признаков
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(f"\n🎯 ВАЖНОСТЬ ПРИЗНАКОВ:")
    print(feature_importance)
    
    # Визуализация важности признаков
    plt.figure(figsize=(10, 6))
    sns.barplot(data=feature_importance, x='importance', y='feature', palette='viridis')
    plt.title('Важность признаков для прогнозирования энергопотребления')
    plt.xlabel('Важность')
    plt.tight_layout()
    plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Визуализация прогнозов vs фактические значения
    plt.figure(figsize=(10, 6))
    plt.scatter(y_test / 1e9, y_pred / 1e9, alpha=0.7, color='blue')
    plt.plot([y_test.min() / 1e9, y_test.max() / 1e9], 
             [y_test.min() / 1e9, y_test.max() / 1e9], 'r--', lw=2)
    plt.xlabel('Фактическое энергопотребление (ГДж)')
    plt.ylabel('Прогнозируемое энергопотребление (ГДж)')
    plt.title('Прогноз vs Факт: EnergyPlus ML Модель')
    plt.grid(True, alpha=0.3)
    plt.text(0.05, 0.95, f'R² = {r2:.4f}', transform=plt.gca().transAxes, 
             fontsize=12, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    plt.tight_layout()
    plt.savefig('prediction_vs_actual.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return model, feature_importance

def main():
    """Основная функция"""
    
    print("🚀 ENERGYPLUS ML АНАЛИЗ: ЗАПУСК")
    print("=" * 50)
    
    # 1. Загрузка и подготовка данных
    df, le_building, le_hvac = load_and_prepare_data()
    
    # 2. Разведочный анализ
    exploratory_analysis(df)
    
    # 3. Обучение ML модели
    model, feature_importance = train_ml_model(df)
    
    print("\n" + "=" * 50)
    print("🎉 ML АНАЛИЗ УСПЕШНО ЗАВЕРШЕН!")
    print("📁 Созданы файлы:")
    print("   - energy_analysis.png (анализ данных)")
    print("   - correlation_matrix.png (корреляции)")
    print("   - feature_importance.png (важность признаков)")
    print("   - prediction_vs_actual.png (качество прогнозов)")
    print("\n🔮 Модель готова для прогнозирования энергопотребления зданий!")
    
    # Сохраняем модель и результаты
    import joblib
    joblib.dump(model, 'energy_prediction_model.pkl')
    feature_importance.to_csv('feature_importance_results.csv', index=False)
    
    print("💾 Модель сохранена: energy_prediction_model.pkl")

if __name__ == "__main__":
    main()
