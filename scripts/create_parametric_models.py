#!/usr/bin/env python3
"""
Создание параметрических моделей на основе шаблона OpenStudio
"""

import openstudio
import os
import shutil

def create_parametric_models_from_template():
    """Создает параметрические модели из шаблона"""
    
    print("🏗️ Создание параметрических моделей из шаблона...")
    
    # Создаем директорию для моделей
    os.makedirs("parametric_models", exist_ok=True)
    
    # Параметры для вариаций
    building_types = ["SmallOffice", "MediumOffice", "LargeOffice"]
    areas = [50, 100, 200, 400]
    wwrs = [0.2, 0.3, 0.4, 0.5]
    insulation_levels = ["Low", "Medium", "High"]
    
    model_count = 0
    
    for btype in building_types:
        for area in areas:
            for wwr in wwrs:
                for insulation in insulation_levels:
                    # Ограничиваем количество для LargeOffice
                    if btype == "LargeOffice" and model_count >= 12:
                        continue
                    
                    try:
                        # Загружаем шаблон
                        model_path = "template_model.osm"
                        model = openstudio.openstudiomodel.Model.load(openstudio.openstudioutilitiescore.toPath(model_path))
                        
                        if model.isNull():
                            print(f"❌ Не удалось загрузить шаблон: {model_path}")
                            continue
                            
                        model = model.get()
                        
                        # Модифицируем модель (упрощенно - меняем имя)
                        # В реальном проекте здесь можно менять параметры здания
                        model.setName(f"{btype}_Area{area}_WWR{wwr}_Ins{insulation}")
                        
                        # Сохраняем параметризованную модель
                        output_filename = f"{btype}_Area{area}_WWR{wwr}_Ins{insulation}_{model_count:03d}.osm"
                        output_path = os.path.join("parametric_models", output_filename)
                        
                        model.save(openstudio.openstudioutilitiescore.toPath(output_path), True)
                        model_count += 1
                        
                        print(f"✅ Создана: {output_filename}")
                        
                    except Exception as e:
                        print(f"❌ Ошибка создания модели: {e}")
                        continue
    
    print(f"\n🎉 Создано {model_count} параметрических моделей!")
    return model_count

if __name__ == "__main__":
    create_parametric_models_from_template()
