-- Midnight Order: Last Days of the Old World (2027)
NDefines.NGame.START_DATE = "2027.1.1.12"
NDefines.NGame.END_DATE = "2040.1.1.1"
NDefines.NDiplomacy.TENSION_TIME_SCALE_START_DATE = "2027.1.1.12"
NDefines.NDiplomacy.TENSION_TIME_SCALE_MONTHLY_FACTOR = 0

-- Ресурсы: девять значений в порядке common/resources/00_resources.txt. Последние два — микросхемы и взрывчатка.
NDefines.NAI.MIN_FACTORIES_TO_WANT_TO_IMPORT = { 0, 0, 0, 0, 0, 0, 5, 15, 5 }

-- Электроэнергия: 1 единица = 10 ТВт·ч в год = 1 уровень электростанции. Единица угля и газа даёт 20 ТВт·ч.
-- Спрос тепловых станций на топливо задаёт модификатор factory_energy_consumption, его раз в месяц считает mo_power_update.
-- Поэтому рост расхода от числа заводов, который есть в базовой игре, выключен.
NDefines.NProduction.RESOURCE_TO_ENERGY_COEFFICIENT = 2.0
NDefines.NProduction.BASE_ENERGY_COST = 1.0
NDefines.NProduction.ENERGY_SCALING_COST_BY_FACTORY_COUNT = 0.0
NDefines.NProduction.ENERGY_SCALE_PER_TRADE_FACTORY_EXPORT = 0.0
NDefines.NProduction.BASE_COUNTRY_ENERGY_PRODUCTION = 2.0

-- Общих ячеек в регионе до 50: раскладка заводов идёт по статистике, в промышленных регионах 25 ячеек не хватает.
NDefines.NBuildings.MAX_SHARED_SLOTS = 50
