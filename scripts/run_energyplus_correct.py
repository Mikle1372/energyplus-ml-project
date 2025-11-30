#!/usr/bin/env python3
"""
Правильный пайплайн для извлечения данных EnergyPlus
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
            print(f"❌ Ошибка: {idf_file.name}")
            return False
            
    except Exception as e:
        print(f"❌ Исключение: {e}")
        return False

def parse_eso_file(eso_file):
    """Парсит ESO файл для извлечения данных энергопотребления"""
    
    try:
        print(f"📊 Анализируем ESO файл: {eso_file.name}")
        
        with open(eso_file, 'r') as f:
            lines = f.readlines()
        
        # Ищем строки с данными счетчиков электроэнергии
        electricity_data = []
        for line in lines:
            if 'Electricity' in line and ',' in line:
                parts = line.strip().split(',')
                if len(parts) >= 2:
                    try:
                        # Пробуем извлечь числовое значение
                        value = float(parts[1])
                        electricity_data.append(value)
                    except:
                        continue
        
        if electricity_data:
            total_energy = sum(electricity_data)
            return {
                'total_energy': total_energy,
                'data_points': len(electricity_data),
                'data_type': 'ESO_electricity'
            }
        
        return None
        
    except Exception as e:
        print(f"❌ Ошибка парсинга ESO: {e}")
        return None

def parse_mtr_file(mtr_file):
    """Парсит MTR файл для извлечения данных счетчиков"""
    
    try:
        print(f"📊 Анализируем MTR файл: {mtr_file.name}")
        
        with open(mtr_file, 'r') as f:
            lines = f.readlines()
        
        # Ищем данные счетчиков
        meter_data = []
        for line in lines:
            if line.strip() and not line.startswith('!'):
                parts = line.strip().split(',')
                if len(parts) >= 2:
                    try:
                        value = float(parts[1])
                        meter_data.append(value)
                    except:
                        continue
        
        if meter_data:
            total_energy = sum(meter_data)
            return {
                'total_energy': total_energy,
                'data_points': len(meter_data),
                'data_type': 'MTR_meter'
            }
        
        return None
        
    except Exception as e:
        print(f"❌ Ошибка парсинга MTR: {e}")
        return None

def extract_energy_data(simulation_dir):
    """Извлекает данные о энергопотреблении из разных файлов"""
    
    try:
        sim_path = Path(simulation_dir)
        
        # Пробуем разные файлы в порядке приоритета
        energy_data = None
        
        # 1. Пробуем MTR файл (данные счетчиков)
        mtr_file = sim_path / "eplusout.mtr"
        if mtr_file.exists():
            energy_data = parse_mtr_file(mtr_file)
            if energy_data:
                return energy_data
        
        # 2. Пробуем ESO файл (детальные результаты)
        eso_file = sim_path / "eplusout.eso"
        if eso_file.exists():
            energy_data = parse_eso_file(eso_file)
            if energy_data:
                return energy_data
        
        # 3. Если не нашли, покажем какие файлы есть
        print(f"📁 Файлы в директории: {[f.name for f in sim_path.glob('*')]}")
        
        return None
        
    except Exception as e:
        print(f"❌ Ошибка извлечения данных: {e}")
        return None

def main():
    """Основная функция"""
    
    print("🚀 ЗАПУСК ПРАВИЛЬНОГО ПАЙПЛАЙНА ENERGYPLUS")
    
    # Файл погоды
    weather_file = "/usr/local/EnergyPlus-25.1.0/EnergyPlus-25.1.0-68a4a7c774-Linux-CentOS7.9.2009-x86_64/WeatherData/USA_CA_San.Francisco.Intl.AP.724940_TMY3.epw"
    
    # Находим все модели
    model_files = list(Path("working_models").glob("*.idf"))
    
    print(f"📁 Найдено моделей: {len(model_files)}")
    
    # Ограничим для теста первыми 5 моделями
    test_models = model_files[:5]
    
    results = []
    successful_sims = 0
    
    # Запускаем симуляции
    for i, model_file in enumerate(test_models):
        print(f"\n--- Симуляция {i+1}/{len(test_models)} ---")
        
        output_dir = f"correct_results/sim_{i:03d}"
        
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
                    'data_type': energy_data['data_type']
                })
                print(f"📊 Энергопотребление: {energy_data['total_energy']:.2f} ({energy_data['data_type']})")
            else:
                print("⚠️ Не удалось извлечь данные")
        else:
            print("❌ Симуляция не удалась")
    
    # Сохраняем результаты
    if results:
        df = pd.DataFrame(results)
        df.to_csv("correct_energyplus_results.csv", index=False)
        
        print(f"\n🎉 УСПЕХ! Получены данные {len(results)} симуляций!")
        print(f"📈 Успешных симуляций: {successful_sims}/{len(test_models)}")
        
        print("\n📊 РЕЗУЛЬТАТЫ:")
        print(df[['model', 'total_energy', 'data_type']])
        
        # Анализ разнообразия данных
        unique_vals = df['total_energy'].nunique()
        print(f"\n🔍 Уникальных значений энергии: {unique_vals} из {len(results)}")
        
        if unique_vals > 1:
            print("✅ ОТЛИЧНО! Разнообразные данные для ML анализа!")
        else:
            print("⚠️ Все значения одинаковые")
            
        print(f"\n💾 Результаты сохранены в: correct_energyplus_results.csv")
        
    else:
        print("❌ Не удалось получить результаты")

if __name__ == "__main__":
    main()
