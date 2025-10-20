SET  search_path to public;
-- аэропорты
CREATE TABLE airports (
    airport_code CHAR(3) PRIMARY KEY,
    airport_name TEXT NOT NULL,
    inn VARCHAR(12) UNIQUE NOT NULL,
    address TEXT NOT NULL,
    phone VARCHAR(20) NOT NULL UNIQUE,
    timezone text NOT NULL
);

-- самолеты
CREATE TABLE aircrafts (
    airport_code CHAR(3) NOT NULL,
    aircraft_code VARCHAR(10) NOT NULL,
    aircraft_name TEXT NOT NULL,
	range integer CHECK (range > 0),
    capacity INTEGER CHECK (capacity > 0),
	PRIMARY KEY (airport_code, aircraft_code),
    FOREIGN KEY(airport_code) REFERENCES airports(airport_code) 
	ON DELETE CASCADE ON UPDATE CASCADE
);
DROP TABLE aircrafts
-- должности
CREATE TABLE positions (
    position_code SERIAL PRIMARY KEY,
    position_name TEXT NOT NULL UNIQUE,
    salary_min INT CHECK (salary_min > 0),
    salary_max INT CHECK (salary_max > salary_min)
);

-- экипажи
CREATE TABLE crews (
    crew_code SERIAL PRIMARY KEY,
    crew_name TEXT NOT NULL UNIQUE
);

-- службы
CREATE TABLE services (
    service_code SERIAL PRIMARY KEY,
    service_name TEXT NOT NULL UNIQUE
);

-- персонал
CREATE TABLE staff (
    person_inn CHAR(12),
    full_name TEXT NOT NULL,
	airport_code CHAR(3) NOT NULL REFERENCES airports(airport_code) ON DELETE CASCADE,
    position_code INT REFERENCES positions(position_code),
    crew_code INT REFERENCES crews(crew_code),
    service_code INT REFERENCES services(service_code)
);

-- маршруты
CREATE TABLE routes (
    route_code INT PRIMARY KEY,
    departure_airport_code CHAR(3) NOT NULL REFERENCES airports(airport_code),
    arrival_airport_code CHAR(3) NOT NULL REFERENCES airports(airport_code),
    aircraft_code VARCHAR(10) NOT NULL,
	assigned_airport_code CHAR(3) NOT NULL,
	flight_hours INT CHECK (flight_hours > 0),
    departure_time TIMESTAMPTZ NOT NULL,
    arrival_time TIMESTAMPTZ NOT NULL,
    FOREIGN KEY (assigned_airport_code, aircraft_code) 
        REFERENCES aircrafts(airport_code, aircraft_code)
	 	ON UPDATE CASCADE ON DELETE CASCADE,
    CHECK (arrival_time > departure_time)
);

-- транзитные маршруты
CREATE TABLE transit_routes (
    route_code INT NOT NULL REFERENCES routes(route_code) ON DELETE CASCADE,
    stop_number INT NOT NULL,
    stop_airport_code CHAR(3) REFERENCES airports(airport_code),
    arrival_time TIMESTAMPTZ NOT NULL,
    departure_time TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (route_code, stop_number),
    CHECK (arrival_time > departure_time)
);
ALTER TABLE transit_routes DROP CONSTRAINT transit_routes_check;
ALTER TABLE transit_routes ADD CHECK (departure_time > arrival_time);

-- Заполнение

INSERT INTO airports (airport_code, airport_name, inn, address, phone, timezone) VALUES
('SVO', 'Шереметьево', '7712010010', 'Москва, шоссе Ленинградское, д. 1', '+74957336655', 'Europe/Moscow'),
('DME', 'Домодедово', '7712020020', 'Московская обл., г. Домодедово', '+74959336677', 'Europe/Moscow'),
('LED', 'Пулково', '7812030030', 'Санкт-Петербург, шоссе Пулковское', '+78123344555', 'Europe/Moscow'),
('KRR', 'Пашковский', '2312040040', 'Краснодар, ул. Ейская, д. 68', '+78612996644', 'Europe/Moscow'),
('OVB', 'Толмачево', '5402050050', 'Новосибирск, ул. Сибирская, д. 1', '+73832465555', 'Asia/Novosibirsk');

INSERT INTO services (service_name) VALUES
('Летная служба'),
('Техническая служба'),
('Служба бортпроводников'),
('Административная служба'),
('Служба безопасности');

INSERT INTO positions (position_name, salary_min, salary_max) VALUES
('Пилот', 150000, 400000),
('Второй пилот', 120000, 250000),
('Бортпроводник', 60000, 120000),
('Старший бортпроводник', 80000, 150000),
('Авиационный техник', 90000, 180000),
('Диспетчер', 100000, 200000),
('Менеджер аэропорта', 120000, 250000),
('Специалист по безопасности', 70000, 140000);

INSERT INTO crews (crew_name) VALUES
('Экипаж Альфа'),
('Экипаж Бета'),
('Экипаж Гамма'),
('Экипаж Дельта'),
('Экипаж Эпсилон');

INSERT INTO aircrafts (airport_code, aircraft_code, aircraft_name, range, capacity) VALUES
('SVO', 'SU1001', 'Airbus A320', 5000, 180),
('SVO', 'SU1002', 'Boeing 737-800', 5500, 189),
('SVO', 'SU1003', 'Airbus A321', 6000, 220),
('DME', 'SU2001', 'Boeing 777', 12000, 350),
('DME', 'SU2002', 'Airbus A330', 11000, 300),
('LED', 'SU3001', 'Sukhoi Superjet', 3000, 98),
('LED', 'SU3002', 'Airbus A319', 4500, 144),
('KRR', 'SU4001', 'Boeing 737', 5000, 189),
('OVB', 'SU5001', 'Airbus A320', 5000, 180);

INSERT INTO staff (person_inn, full_name, airport_code, position_code, crew_code, service_code) VALUES
('123456789012', 'Иванов Алексей Сергеевич', 'SVO', 1, 1, 1),
('123456789013', 'Петров Дмитрий Владимирович', 'SVO', 2, 1, 1),
('123456789014', 'Сидорова Мария Ивановна', 'SVO', 4, 1, 3),
('123456789015', 'Козлов Андрей Николаевич', 'SVO', 5, NULL, 2),
('123456789016', 'Никитина Елена Петровна', 'DME', 1, 2, 1),
('123456789017', 'Федоров Сергей Михайлович', 'DME', 3, 2, 3),
('123456789018', 'Волкова Ольга Дмитриевна', 'LED', 1, 3, 1),
('123456789019', 'Белов Александр Игоревич', 'LED', 5, NULL, 2),
('123456789020', 'Григорьева Татьяна Викторовна', 'KRR', 6, NULL, 4),
('123456789021', 'Семенов Павел Олегович', 'OVB', 1, 4, 1);

INSERT INTO routes (route_code, departure_airport_code, arrival_airport_code, aircraft_code, assigned_airport_code, flight_hours, departure_time, arrival_time) VALUES
(1001, 'SVO', 'LED', 'SU1001', 'SVO', 2, '2024-12-01 08:00:00+03', '2024-12-01 10:00:00+03'),
(1002, 'LED', 'SVO', 'SU1001', 'SVO', 2, '2024-12-01 12:00:00+03', '2024-12-01 14:00:00+03'),
(1003, 'SVO', 'DME', 'SU1002', 'SVO', 1, '2024-12-01 09:00:00+03', '2024-12-01 10:00:00+03'),
(1004, 'DME', 'KRR', 'SU2001', 'DME', 3, '2024-12-01 11:00:00+03', '2024-12-01 14:00:00+03'),
(1005, 'KRR', 'DME', 'SU2001', 'DME', 3, '2024-12-01 16:00:00+03', '2024-12-01 19:00:00+03'),
(1006, 'LED', 'OVB', 'SU3001', 'LED', 5, '2024-12-01 10:00:00+03', '2024-12-01 15:00:00+07'),
(1007, 'OVB', 'LED', 'SU3001', 'LED', 5, '2024-12-01 17:00:00+07', '2024-12-01 22:00:00+03'),
(1008, 'SVO', 'KRR', 'SU1003', 'SVO', 3, '2024-12-01 14:00:00+03', '2024-12-01 17:00:00+03'),
(1009, 'DME', 'SVO', 'SU2002', 'DME', 1, '2024-12-01 15:00:00+03', '2024-12-01 16:00:00+03'),
(1010, 'OVB', 'KRR', 'SU5001', 'OVB', 5, '2024-12-01 08:00:00+07', '2024-12-01 13:00:00+03');

INSERT INTO transit_routes (route_code, stop_number, stop_airport_code, arrival_time, departure_time) VALUES
(1006, 1, 'DME', '2024-12-01 11:30:00+03', '2024-12-01 12:30:00+03'),
(1007, 1, 'DME', '2024-12-01 19:30:00+03', '2024-12-01 20:30:00+03'),
(1010, 1, 'DME', '2024-12-01 10:00:00+03', '2024-12-01 11:00:00+03');
