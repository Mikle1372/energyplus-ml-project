#!/usr/bin/env python3
"""
Простой пайплайн для запуска EnergyPlus симуляций с готовыми моделями
"""

import os
import subprocess
import pandas as pd
from pathlib import Path

def run_single_simulation(idf_file, output_dir, weather_file):
    """Запускает одну симуляцию EnergyPlus"""
    
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"🔥 Запускаем: {idf_file.name}")
        
        cmd = [
            "energyplus",
            "-d", output_dir,
            "-w", weather_file,
            str(idf_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ Успех: {idf_file.name}")
            return True
        else:
            print(f"❌ Ошибка: {idf_file.name} - {result.stderr[:100]}")
            return False
            
    except Exception as e:
        print(f"❌ Исключение: {e}")
        return False

def extract_energy_data(simulation_dir):
    """Извлекает данные о энергопотреблении"""
    
    try:
        # Основной файл результатов
        csv_file = Path(simulation_dir) / "eplusout.csv"
        
        if csv_file.exists():
            df = pd.read_csv(csv_file)
            
            # Ищем колонки с энергопотреблением
            energy_cols = [col for col in df.columns if any(word in col.upper() for word in 
                           ['ELECTRICITY', 'ENERGY', 'POWER', 'KWH'])]
            
            if energy_cols:
                # Суммируем потребление электроэнергии
                total_energy = df[energy_cols[0]].sum()
                return {
                    'total_energy': total_energy,
                    'data_points': len(df),
                    'columns': energy_cols[0]
                }
        
        return None
        
    except Exception as e:
        print(f"❌ Ошибка извлечения данных: {e}")
        return None

def main():
    """Основная функция"""
    
    print("🚀 ЗАПУСК ПАЙПЛАЙНА ENERGYPLUS С ГОТОВЫМИ МОДЕЛЯМИ")
    
    # Файл погоды
    weather_file = "/usr/local/EnergyPlus-25.1.0/EnergyPlus-25.1.0-68a4a7c774-Linux-CentOS7.9.2009-x86_64/WeatherData/USA_CA_San.Francisco.Intl.AP.724940_TMY3.epw"
    
    # Находим все модели
    model_files = list(Path("working_models").glob("*.idf"))
    
    print(f"📁 Найдено моделей: {len(model_files)}")
    
    # Ограничим для теста первыми 10 моделями
    test_models = model_files[:10]
    
    results = []
    successful_sims = 0
    
    # Запускаем симуляции
    for i, model_file in enumerate(test_models):
        print(f"\n--- Симуляция {i+1}/{len(test_models)} ---")
        
        output_dir = f"simulation_results/sim_{i:03d}"
        
        # Запускаем симуляцию
        success = run_single_simulation(model_file, output_dir, weather_file)
        
        if success:
            successful_sims += 1
            
            # Извлекаем данные
            energy_data = extract_energy_data(output_dir)
            
            if energy_data:
                results.append({
                    'model': model_file.name,
                    'total_energy': energy_data['total_energy'],
                    'data_points': energy_data['data_points'],
                    'energy_column': energy_data['columns']
                })
                print(f"📊 Энергопотребление: {energy_data['total_energy']:.2f}")
            else:
                print("⚠️ Не удалось извлечь данные")
    
    # Сохраняем результаты
    if results:
        df = pd.DataFrame(results)
        df.to_csv("energyplus_results.csv", index=False)
        
        print(f"\n🎉 УСПЕХ! Получены данные {len(results)} симуляций!")
        print(f"📈 Успешных симуляций: {successful_sims}/{len(test_models)}")
        
        print("\n📊 РЕЗУЛЬТАТЫ:")
        print(df[['model', 'total_energy']].head(10))
        
        # Анализ разнообразия данных
        unique_vals = df['total_energy'].nunique()
        print(f"\n🔍 Уникальных значений энергии: {unique_vals} из {len(results)}")
        
        if unique_vals > 1:
            print("✅ ОТЛИЧНО! Разнообразные данные для ML анализа!")
        else:
            print("⚠️ Все значения одинаковые")
            
        print(f"\n💾 Результаты сохранены в: energyplus_results.csv")
        
    else:
        print("❌ Не удалось получить результаты")

if __name__ == "__main__":
    main()
