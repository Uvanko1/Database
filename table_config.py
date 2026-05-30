TABLES_CONFIG = {
    "Specializations": {
        "display_sql": "SELECT * FROM vw_specializations",
        "fields": {
            "name": "text"
        },
        "labels": {
            "specialization_id": "ID Специализации",
            "name": "Название специализации"
        }
    },

    "FlightCategory": {
        "display_sql": "SELECT * FROM vw_flight_categories",
        "fields": {
            "name": "text",
            "tickets_allowed": "bool"
        },
        "labels": {
            "category_id": "ID Категории",
            "name": "Название категории",
            "tickets_allowed": "Разрешить продажу билетов"
        }
    },

    "FlightStatus": {
        "display_sql": "SELECT * FROM vw_flight_statuses",
        "fields": {
            "name": "text"
        },
        "labels": {
            "status_id": "ID Статуса рейса",
            "name": "Статус рейса"
        }
    },

    "TicketStatus": {
        "display_sql": "SELECT * FROM vw_ticket_statuses",
        "fields": {
            "status_name": "text"
        },
        "labels": {
            "status_id": "ID Статуса билета",
            "status_name": "Статус билета"
        }
    },

    "Airports": {
        "display_sql": "SELECT * FROM vw_airports",
        "fields": {
            "name": "text",
            "city": "text",
            "country": "text"
        },
        "labels": {
            "airport_id": "ID Аэропорта",
            "name": "Название аэропорта",
            "city": "Город",
            "country": "Страна"
        }
    },

    "Agency": {
        "display_sql": "SELECT * FROM vw_agencies",
        "fields": {
            "name": "text",
            "contact_info": "text"
        },
        "labels": {
            "agency_id": "ID Агентства",
            "name": "Название агентства",
            "contact_info": "Контакты / Реквизиты"
        }
    },

    "AircraftType": {
        "display_sql": "SELECT * FROM vw_aircraft_types",
        "fields": {
            "model_name": "text",
            "capacity": "int",
            "range_km": "int"
        },
        "labels": {
            "model_name": "Модель воздушного судна",
            "capacity": "Пассажировместимость (чел.)",
            "range_km": "Дальность полета (км)"
        }
    },

    "Aircraft": {
        "display_sql": "SELECT * FROM vw_aircrafts",
        "fields": {
            "type_id": "type_list"
        },
        "labels": {
            "type_id": "Тип самолёта",
            "aircraft_id": "ID Самолета",
            "board_number": "Бортовой номер",
            "model_name": "Модель самолета",
            "capacity": "Вместимость",
            "range_km": "Дальность (км)"
        }
    },

    "Passenger": {
        "display_sql": "SELECT * FROM vw_passengers",
        "fields": {
            "last_name": "text",
            "first_name": "text",
            "middle_name": "text",
            "passport_number": "text",
            "foreign_passport_number": "text",
            "sex": "sex",
            "birth_date": "date"
        },
        "labels": {
            "last_name": "Фамилия",
            "first_name": "Имя",
            "middle_name": "Отчество",
            "passenger_id": "ID Пассажира",
            "passenger_name": "ФИО Пассажира",
            "passport_number": "Внутренний паспорт",
            "foreign_passport_number": "Загранпаспорт",
            "sex": "Пол",
            "birth_date": "Дата рождения"
        }
    },

    "Employee": {
        "display_sql": "SELECT * FROM vw_employees",
        "fields": {
            "last_name": "text",
            "first_name": "text",
            "middle_name": "text",
            "sex": "sex",
            "birth_date": "date",
            "hire_date": "date",
            "salary": "int",
            "department_id": "dept_list",
            "specialization_id": "spec_list"
        },
        "labels": {
            "department_id": "Отдел",
            "specialization_id": "Специальность",
            "last_name": "Фамилия",
            "first_name": "Имя",
            "middle_name": "Отчество",
            "employee_id": "ID Сотрудника",
            "employee_name": "ФИО Сотрудника",
            "sex": "Пол",
            "birth_date": "Дата рождения",
            "hire_date": "Дата приема на работу",
            "salary": "Оклад (руб.)",
            "department": "Отдел компании",
            "specialization": "Специализация"
        }
    },

    "Department": {
        "display_sql": "SELECT * FROM vw_departments",
        "fields": {
            "name": "text",
            "description": "text",
            "head_id": "emp_list"
        },
        "labels": {
            "name": "Название отдела",
            "head_id": "Руководитель отдела",
            "department_id": "ID Отдела",
            "department_name": "Название отдела",
            "description": "Описание деятельности",
            "head_of_department": "Руководитель отдела"
        }
    },

    "Pilot": {
        "display_sql": "SELECT * FROM vw_pilots",
        "fields": {
            "employee_id": "emp_list",
            "license_number": "text",
            "license_expiry": "date",
            "flight_hours": "int"
        },
        "labels": {
            "employee_id": "Пилот",
            "employee_name": "ФИО Пилота",
            "license_number": "Номер лицензии",
            "license_expiry": "Срок действия лицензии",
            "flight_hours": "Налет (часов)"
        }
    },

    "Technician": {
        "display_sql": "SELECT * FROM vw_technicians",
        "fields": {
            "employee_id": "emp_list",
            "qualification_level": "text",
            "specialization": "text"
        },
        "labels": {
            "employee_id": "Техник",
            "employee_name": "ФИО Техника",
            "qualification_level": "Разряд / Квалификация",
            "specialization": "Профиль обслуживания"
        }
    },

    "Dispatcher": {
        "display_sql": "SELECT * FROM vw_dispatchers",
        "fields": {
            "employee_id": "emp_list",
            "shift_type": "text"
        },
        "labels": {
            "employee_id": "Диспетчер",
            "employee_name": "ФИО Диспетчера",
            "shift_type": "Тип смены / График"
        }
    },

    "Cashier": {
        "display_sql": "SELECT * FROM vw_cashiers",
        "fields": {
            "employee_id": "emp_list",
            "cashbox_number": "int"
        },
        "labels": {
            "employee_id": "Кассир",
            "employee_name": "ФИО Кассира",
            "cashbox_number": "Номер кассового окна"
        }
    },

    "SecurityStaff": {
        "display_sql": "SELECT * FROM vw_security_staff",
        "fields": {
            "employee_id": "emp_list",
            "rank": "text"
        },
        "labels": {
            "employee_id": "Сотрудник СБ",
            "employee_name": "ФИО Сотрудника СБ",
            "rank": "Звание / Квалификация"
        }
    },

    "Brigade": {
        "display_sql": "SELECT * FROM vw_brigades",
        "fields": {
            "name": "text",
            "department_id": "dept_list"
        },
        "labels": {
            "brigade_id": "Бригада",
            "name": "Название бригады",
            "department_id": "Отдел",
            "brigade_name": "Название бригады",
            "department": "Закрепленный отдел"
        }
    },

    "BrigadeMember": {
        "display_sql": "SELECT * FROM vw_brigade_members",
        "fields": {
            "brigade_id": "brigade_list",
            "employee_id": "emp_list"
        },
        "labels": {
            "brigade_id": "Бригада",
            "employee_id": "Сотрудник",
            "brigade_name": "Название бригады",
            "employee_name": "ФИО Сотрудника",
            "specialization": "Роль / Специализация"
        }
    },

    "AircraftBrigade": {
        "display_sql": "SELECT * FROM vw_aircraft_brigades",
        "fields": {
            "aircraft_id": "aircraft_list",
            "brigade_id": "brigade_list"
        },
        "labels": {
            "aircraft_id": "Самолёт",
            "brigade_id": "Бригада",
            "board_number": "Бортовой номер самолёта",
            "model_name": "Модель самолета",
            "brigade": "Закрепленная бригада"
        }
    },

    "Flight": {
        "display_sql": "SELECT * FROM vw_flights",
        "fields": {
            "flight_number": "text",
            "origin_id": "airport_list",
            "destination_id": "airport_list",
            "transfer_point": "airport_list",
            "category_id": "category_list",
            "price": "float",
            "min_ticket_count": "int"
        },
        "labels": {
            "origin_id": "Аэропорт вылета",
            "destination_id": "Аэропорт прибытия",
            "transfer_point": "Промежуточный аэропорт",
            "category_id": "Категория",
            "flight_id": "Шаблон рейса",
            "flight_number": "Номер рейса",
            "departure_airport": "Аэропорт отправления",
            "arrival_airport": "Аэропорт прибытия",
            "transfer_airport": "Промежуточный аэропорт",
            "category": "Категория рейса",
            "price": "Базовая стоимость (руб.)",
            "min_ticket_count": "Минимум пассажиров"
        }
    },

    "FlightInstance": {
        "display_sql": "SELECT * FROM vw_flight_instances",
        "fields": {
            "flight_id": "flight_list",
            "aircraft_id": "aircraft_list",
            "departure_datetime": "datetime",
            "arrival_datetime": "datetime",
            "actual_departure": "datetime",
            "actual_arrival": "datetime",
            "status_id": "fstatus_list",
            "delay_reason": "text"
        },
        "labels": {
            "flight_id": "Маршрут",
            "aircraft_id": "Самолёт",
            "status_id": "Статус",
            "instance_id": "Вылет",
            "flight_number": "Номер рейса",
            "board_number": "Бортовой номер ВС",
            "model_name": "Модель назначенного самолета",
            "departure_datetime": "Вылет (Расписание)",
            "arrival_datetime": "Прилет (Расписание)",
            "actual_departure": "Вылет (Фактический)",
            "actual_arrival": "Прилет (Фактический)",
            "status": "Статус выполнения",
            "delay_reason": "Причина задержки"
        }
    },

    "Ticket": {
        "display_sql": "SELECT * FROM vw_tickets",
        "fields": {
            "passenger_id": "passenger_list",
            "instance_id": "instance_list",
            "seat_number": "text",
            "purchase_date": "datetime",
            "refund_date": "datetime",
            "status_id": "tstatus_list",
            "agency_id": "agency_list"
        },
        "labels": {
            "passenger_id": "Пассажир",
            "instance_id": "Вылет",
            "status_id": "Статус",
            "agency_id": "Агентство",
            "ticket_id": "ID Билета",
            "ticket_number": "Номер авиабилета",
            "passenger_name": "ФИО Пассажира",
            "flight_number": "Номер рейса",
            "departure_datetime": "Дата/Время вылета",
            "seat_number": "Номер места",
            "purchase_date": "Дата и время покупки",
            "refund_date": "Дата и время возврата",
            "status_name": "Текущий статус билета",
            "sales_point": "Точка продажи"
        }
    },

    "Baggage": {
        "display_sql": "SELECT * FROM vw_baggage",
        "fields": {
            "ticket_id": "ticket_list",
            "weight": "float",
            "status": "bag_status"
        },
        "labels": {
            "ticket_id": "Билет",
            "baggage_tag": "Номер багажной бирки",
            "ticket_number": "Авиабилет",
            "passenger_name": "Пассажир-владелец",
            "flight_number": "Номер рейса",
            "weight": "Вес багажа (кг)",
            "status": "Статус багажа"
        }
    },

    "CheckPassenger": {
        "display_sql": "SELECT * FROM vw_passenger_checks",
        "fields": {
            "ticket_id": "ticket_list",
            "check_datetime": "datetime",
            "passed": "bool",
            "inspector_id": "emp_list"
        },
        "labels": {
            "passed": "Пройдена",
            "ticket_id": "Билет",
            "inspector_id": "Инспектор",
            "check_number": "Номер карточки досмотра",
            "ticket_number": "Номер авиабилета",
            "passenger_name": "Проверяемый пассажир",
            "flight_number": "Рейс",
            "check_datetime": "Время досмотра",
            "result": "Результат проверки",
            "inspector": "Инспектор службы безопасности"
        }
    },

    "MedicalCheck": {
        "display_sql": "SELECT * FROM vw_medical_checks",
        "fields": {
            "pilot_id": "emp_list",
            "check_date": "date",
            "result": "med_status"
        },
        "labels": {
            "pilot_id": "Пилот",
            "result": "Результат",
            "pilot_name": "ФИО Пилота",
            "check_date": "Дата прохождения медкомиссии",
            "check_result": "Медицинское заключение"
        }
    },

    "TechnicalInspection": {
        "display_sql": "SELECT * FROM vw_technical_inspections",
        "fields": {
            "aircraft_id": "aircraft_list",
            "inspection_date": "date",
            "result": "aircraft_status"
        },
        "labels": {
            "aircraft_id": "Самолёт",
            "result": "Результат",
            "board_number": "Бортовой номер ВС",
            "inspection_date": "Дата проведения ТО",
            "inspection_result": "Заключение технической комиссии"
        }
    },

    "Repair": {
        "display_sql": "SELECT * FROM vw_repairs",
        "fields": {
            "aircraft_id": "aircraft_list",
            "start_date": "date",
            "end_date": "date",
            "description": "text"
        },
        "labels": {
            "aircraft_id": "Самолёт",
            "board_number": "Бортовой номер ВС",
            "start_date": "Начало ремонтных работ",
            "end_date": "Завершение ремонтных работ",
            "description": "Перечень устраненных дефектов"
        }
    },

    "FlightPreparation": {
        "display_sql": "SELECT * FROM vw_flight_preparations",
        "fields": {
            "instance_id": "instance_list",
            "preparation_type": "text",
            "status": "text",
            "employee_id": "emp_list"
        },
        "labels": {
            "instance_id": "Вылет",
            "employee_id": "Сотрудник",
            "preparation_id": "ID Записи подготовки",
            "flight_number": "Номер рейса",
            "preparation_type": "Тип операции обслуживания",
            "status": "Статус готовности",
            "responsible_employee": "Ответственное лицо (Сотрудник)"
        }
    },

    "FlightCrew": {
        "display_sql": "SELECT * FROM vw_flight_crews",
        "fields": {
            "instance_id": "instance_list",
            "brigade_id": "brigade_list"
        },
        "labels": {
            "instance_id": "Вылет",
            "brigade_id": "Бригада",
            "flight_number": "Номер назначенного рейса",
            "departure_datetime": "Дата/Время вылета",
            "brigade_name": "Назначенная летная бригада"
        }
    }
}