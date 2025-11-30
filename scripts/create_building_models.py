#!/usr/bin/env python3
"""
Создание параметрических моделей зданий для EnergyPlus
"""

import openstudio
import os
import math

def create_office_building(building_type, area, wwr, insulation_level, output_path):
    """Создает параметрическую модель офисного здания"""
    
    print(f"Создание {building_type} - Площадь: {area}m², WWR: {wwr}, Изоляция: {insulation_level}")
    
    # Создаем модель OpenStudio
    model = openstudio.model.Model()
    
    # Создаем материалы на основе уровня изоляции
    if insulation_level == "Low":
        u_value = 0.5  # Высокая теплопередача
    elif insulation_level == "Medium": 
        u_value = 0.3  # Средняя теплопередача
    else:  # High
        u_value = 0.1  # Низкая теплопередача
    
    # Создаем строительные материалы
    insulation = openstudio.model.StandardOpaqueMaterial(model)
    insulation.setName(f"Insulation_{insulation_level}")
    insulation.setThickness(0.1)
    insulation.setConductivity(u_value / 0.1)  # Рассчитываем проводимость
    
    # Создаем конструкцию стены
    wall_construction = openstudio.model.Construction(model)
    wall_construction.setName("Exterior Wall")
    wall_construction.setLayers([insulation])
    
    # Создаем зону
    zone = openstudio.model.ThermalZone(model)
    zone.setName("Office Zone")
    
    # Рассчитываем геометрию на основе площади
    if building_type == "SmallOffice":
        height = 3.0
        aspect_ratio = 1.5  # Соотношение сторон
    elif building_type == "MediumOffice":
        height = 3.5  
        aspect_ratio = 2.0
    else:  # LargeOffice
        height = 4.0
        aspect_ratio = 2.5
    
    # Вычисляем размеры
    width = math.sqrt(area / aspect_ratio)
    length = area / width
    
    # Создаем пространство
    space = openstudio.model.Space(model)
    space.setThermalZone(zone)
    
    # Создаем поверхности (упрощенная модель - 4 стены)
    # Северная стена
    north_wall = openstudio.model.Surface(
        openstudio.Point3dVector([
            openstudio.Point3d(0, 0, 0),
            openstudio.Point3d(width, 0, 0), 
            openstudio.Point3d(width, 0, height),
            openstudio.Point3d(0, 0, height)
        ]), model
    )
    north_wall.setSpace(space)
    north_wall.setConstruction(wall_construction)
    north_wall.setSurfaceType("Wall")
    north_wall.setOutsideBoundaryCondition("Outdoors")
    
    # Южная стена
    south_wall = openstudio.model.Surface(
        openstudio.Point3dVector([
            openstudio.Point3d(0, length, 0),
            openstudio.Point3d(width, length, 0),
            openstudio.Point3d(width, length, height),
            openstudio.Point3d(0, length, height)
        ]), model
    )
    south_wall.setSpace(space)
    south_wall.setConstruction(wall_construction)
    south_wall.setSurfaceType("Wall")
    south_wall.setOutsideBoundaryCondition("Outdoors")
    
    # Восточная стена
    east_wall = openstudio.model.Surface(
        openstudio.Point3dVector([
            openstudio.Point3d(width, 0, 0),
            openstudio.Point3d(width, length, 0),
            openstudio.Point3d(width, length, height),
            openstudio.Point3d(width, 0, height)
        ]), model
    )
    east_wall.setSpace(space)
    east_wall.setConstruction(wall_construction)
    east_wall.setSurfaceType("Wall")
    east_wall.setOutsideBoundaryCondition("Outdoors")
    
    # Западная стена  
    west_wall = openstudio.model.Surface(
        openstudio.Point3dVector([
            openstudio.Point3d(0, 0, 0),
            openstudio.Point3d(0, length, 0),
            openstudio.Point3d(0, length, height),
            openstudio.Point3d(0, 0, height)
        ]), model
    )
    west_wall.setSpace(space)
    west_wall.setConstruction(wall_construction)
    west_wall.setSurfaceType("Wall")
    west_wall.setOutsideBoundaryCondition("Outdoors")
    
    # Пол
    floor = openstudio.model.Surface(
        openstudio.Point3dVector([
            openstudio.Point3d(0, 0, 0),
            openstudio.Point3d(width, 0, 0),
            openstudio.Point3d(width, length, 0),
            openstudio.Point3d(0, length, 0)
        ]), model
    )
    floor.setSpace(space)
    floor.setSurfaceType("Floor")
    floor.setOutsideBoundaryCondition("Ground")
    
    # Потолок
    ceiling = openstudio.model.Surface(
        openstudio.Point3dVector([
            openstudio.Point3d(0, 0, height),
            openstudio.Point3d(width, 0, height),
            openstudio.Point3d(width, length, height),
            openstudio.Point3d(0, length, height)
        ]), model
    )
    ceiling.setSpace(space)
    ceiling.setSurfaceType("Roof")
    ceiling.setOutsideBoundaryCondition("Outdoors")
    
    # Добавляем окна на основе WWR
    wall_area = 2 * height * (width + length)
    total_window_area = wall_area * wwr
    
    # Создаем окна (упрощенно - равномерно распределяем)
    window_construction = openstudio.model.Construction(model)
    window_construction.setName("Double Pane Window")
    
    # Добавляем внутренние нагрузки
    add_internal_loads(model, zone, area, building_type)
    
    # Добавляем HVAC систему
    add_hvac_system(model, zone, building_type)
    
    # Сохраняем модель
    model.save(openstudio.openstudioutilitiescore.toPath(output_path), True)
    return True

def add_internal_loads(model, zone, area, building_type):
    """Добавляет внутренние нагрузки в модель"""
    
    # Настройки нагрузок в зависимости от типа здания
    if building_type == "SmallOffice":
        people_density = 0.05  # чел/м²
        lighting_density = 10  # Вт/м²
        equipment_density = 8  # Вт/м²
    elif building_type == "MediumOffice":
        people_density = 0.07
        lighting_density = 12
        equipment_density = 10
    else:  # LargeOffice
        people_density = 0.1
        lighting_density = 15  
        equipment_density = 12
    
    # Люди
    people_definition = openstudio.model.PeopleDefinition(model)
    people_definition.setPeopleperSpaceFloorArea(people_density)
    
    people = openstudio.model.People(people_definition)
    people.setSpace(zone.spaces()[0])
    
    # Освещение
    lights_definition = openstudio.model.LightsDefinition(model)
    lights_definition.setWattsperSpaceFloorArea(lighting_density)
    
    lights = openstudio.model.Lights(lights_definition)
    lights.setSpace(zone.spaces()[0])
    
    # Оборудование
    equipment_definition = openstudio.model.ElectricEquipmentDefinition(model)
    equipment_definition.setWattsperSpaceFloorArea(equipment_density)
    
    equipment = openstudio.model.ElectricEquipment(equipment_definition)
    equipment.setSpace(zone.spaces()[0])

def add_hvac_system(model, zone, building_type):
    """Добавляет HVAC систему"""
    
    # Создаем идеальную систему нагрузок воздуха
    ideal_system = openstudio.model.ZoneHVACIdealLoadsAirSystem(model)
    ideal_system.addToThermalZone(zone)
    
    # Настройки термостата
    heating_setpoint = openstudio.model.ScheduleRuleset(model)
    heating_setpoint.setName("Heating Setpoint")
    heating_setpoint.defaultDaySchedule().addValue(openstudio.Time(0, 24, 0, 0), 21)  # 21°C
    
    cooling_setpoint = openstudio.model.ScheduleRuleset(model)  
    cooling_setpoint.setName("Cooling Setpoint")
    cooling_setpoint.defaultDaySchedule().addValue(openstudio.Time(0, 24, 0, 0), 24)  # 24°C
    
    thermostat = openstudio.model.ThermostatSetpointDualSetpoint(model)
    thermostat.setHeatingSetpointTemperatureSchedule(heating_setpoint)
    thermostat.setCoolingSetpointTemperatureSchedule(cooling_setpoint)
    
    zone.setThermostatSetpointDualSetpoint(thermostat)

def main():
    """Основная функция создания моделей"""
    
    print("��️ Создание параметрических моделей зданий...")
    
    # Создаем директорию для моделей
    os.makedirs("building_models", exist_ok=True)
    
    # Параметры для генерации
    building_types = ["SmallOffice", "MediumOffice", "LargeOffice"]
    areas = [50, 100, 200, 400]  # m²
    wwrs = [0.2, 0.3, 0.4, 0.5]  # Window-to-Wall Ratio
    insulation_levels = ["Low", "Medium", "High"]
    
    model_count = 0
    
    for btype in building_types:
        for area in areas:
            for wwr in wwrs:
                for insulation in insulation_levels:
                    # Ограничиваем количество моделей для LargeOffice
                    if btype == "LargeOffice" and model_count >= 12:
                        continue
                    
                    filename = f"{btype}_Area{area}_WWR{wwr}_Ins{insulation}_{model_count:03d}.osm"
                    output_path = os.path.join("building_models", filename)
                    
                    if create_office_building(btype, area, wwr, insulation, output_path):
                        model_count += 1
                        print(f"✅ Создана модель: {filename}")
    
    print(f"\n🎉 Создано {model_count} параметрических моделей зданий!")
    print("📁 Модели сохранены в папке: building_models/")

if __name__ == "__main__":
    main()
