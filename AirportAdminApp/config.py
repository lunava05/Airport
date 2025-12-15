# config.py
DB_CONFIG = {
    'host': '192.168.56.101',
    'port': 5432,
    'dbname': 'airport_db',
    'user': 'postgres',
    'password': 'postgres'
}

TABLE_TITLES = {
    "airports": "Аэропорты",
    "aircrafts": "Самолёты",
    "positions": "Должности",
    "crews": "Экипажи",
    "services": "Службы",
    "staff": "Персонал",
    "routes": "Маршруты",
    "transit_routes": "Транзитные остановки"
}

COLUMN_TITLES = {
    "airports": {
        "airport_code": "Код аэропорта",
        "airport_name": "Название аэропорта",
        "inn": "ИНН",
        "address": "Адрес",
        "phone": "Телефон",
        "timezone": "Часовой пояс",
        "aircraft_count":"Количество самолётов",
        "total_capacity": "Общая вместимость",
        "avg_range":"Средняя дальность"


    },
    "aircrafts": {
        "airport_code": "Код аэропорта",
        "aircraft_code": "Код самолёта",
        "aircraft_name": "Название самолёта",
        "range": "Дальность полёта",
        "capacity": "Вместимость"
    },
    "positions": {
        "position_code": "Код должности",
        "position_name": "Название должности",
        "salary_min": "Зарплата (мин)",
        "salary_max": "Зарплата (макс)"
    },
    "crews": {
        "crew_code": "Код экипажа",
        "crew_name": "Название экипажа"
    },
    "services": {
        "service_code": "Код службы",
        "service_name": "Название службы"
    },
    "staff": {
        "person_inn": "ИНН",
        "full_name": "ФИО",
        "airport_code": "Код аэропорта",
        "position_code": "Код должности",
        "crew_code": "Код экипажа",
        "service_code": "Код службы"
    },
    "routes": {
        "route_code": "Код маршрута",
        "departure_airport_code": "Аэропорт вылета",
        "arrival_airport_code": "Аэропорт прилёта",
        "aircraft_code": "Код самолёта",
        "assigned_airport_code": "Аэропорт базирования",
        "flight_hours": "Время полёта (часы)",
        "departure_time": "Время вылета",
        "arrival_time": "Время прибытия"
    },
    "transit_routes": {
        "route_code": "Код маршрута",
        "stop_number": "№ остановки",
        "stop_airport_code": "Код аэропорта",
        "arrival_time": "Время прибытия",
        "departure_time": "Время вылета"
    }
}