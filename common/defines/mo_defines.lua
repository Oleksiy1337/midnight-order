-- Midnight Order: Last Days of the Old World (2027)
NDefines.NGame.START_DATE = "2027.1.1.12"
NDefines.NGame.END_DATE = "2040.1.1.1"
NDefines.NDiplomacy.TENSION_TIME_SCALE_START_DATE = "2027.1.1.12"
NDefines.NDiplomacy.TENSION_TIME_SCALE_MONTHLY_FACTOR = 0

-- Ресурсы: девять значений в порядке common/resources/00_resources.txt. Последние два — микросхемы и взрывчатка.
NDefines.NAI.MIN_FACTORIES_TO_WANT_TO_IMPORT = { 0, 0, 0, 0, 0, 0, 5, 15, 5 }

-- Энергия: уголь и газ стоят дороже, чем в базовой игре, поэтому крупной промышленности нужен свой уголь, импорт или атомные станции.
NDefines.NProduction.RESOURCE_TO_ENERGY_COEFFICIENT = 3.0
