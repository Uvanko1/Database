import streamlit as st
from datetime import date
from db_service import run_query
import dictionaries as dicts


def show_analytics_page():
    st.title("Модуль расширенной бизнес-аналитики")

    user_role = st.session_state.get("user_role", "cashier")

    if user_role == "cashier":
        st.info(
            "Режим кассира: доступен просмотр свободных мест и интерактивной карты кресел для оформления билетов.")
    else:
        st.markdown(
            "Каждый отчет адаптирован для чтения: технические ID заменены на реальные наименования, ФИО и названия объектов.")

    airport_dict = dicts.get_airport_dict()
    dept_dict = dicts.get_department_dict()
    spec_dict = dicts.get_specialization_dict()
    instance_dict = dicts.get_instance_dict()
    cat_dict = dicts.get_flight_category_dict()
    type_dict = dicts.get_aircraft_type_dict()

    if user_role != "cashier":

        with st.expander("1. Сводный анализ кадрового состава аэропорта"):
            st.markdown("##### Фильтры сотрудников")
            col1, col2 = st.columns(2)
            with col1:
                sel_dept = st.selectbox("Отдел:", ["Все отделы"] + list(dept_dict.keys()), key="an_1_dept")
            with col2:
                sel_spec = st.selectbox("Специализация:", ["Все специализации"] + list(spec_dict.keys()),
                                        key="an_1_spec")

            sql_1 = """
                SELECT 
                    employee_name AS "ФИО Сотрудника",
                    sex AS "Пол",
                    DATE_PART('year', AGE(CURRENT_DATE, birth_date::date)) AS "Возраст",
                    DATE_PART('year', AGE(CURRENT_DATE, hire_date::date)) AS "Стаж (лет)",
                    salary AS "Оклад ($)",
                    department AS "Отдел",
                    specialization AS "Специализация"
                FROM vw_employees
                WHERE (%s = 'Все отделы' OR department = %s)
                  AND (%s = 'Все специализации' OR specialization = %s)
            """
            df_1 = run_query(sql_1, (sel_dept, sel_dept, sel_spec, sel_spec))
            if df_1 is not None and not df_1.empty:
                st.dataframe(df_1, use_container_width=True, hide_index=True)
            else:
                st.info("Нет данных, соответствующих выбранным критериям.")

        with st.expander("2. Метрики летной бригады на конкретном рейсе"):
            sel_inst_2 = st.selectbox("Выберите авиарейс из расписания:",
                                      ["Все доступные рейсы"] + list(instance_dict.keys()), key="an_2_inst")

            sql_2 = """
                WITH workers AS (
                    SELECT DISTINCT 
                        ve.employee_name, 
                        b.name AS brigade_name,
                        ve.birth_date, 
                        ve.salary
                    FROM FlightCrew fc
                    JOIN Brigade b ON b.brigade_id = fc.brigade_id
                    JOIN BrigadeMember bm ON bm.brigade_id = b.brigade_id
                    JOIN vw_employees ve ON ve.employee_id = bm.employee_id
                    WHERE (%s = 'Все доступные рейсы' OR fc.instance_id = %s)
                )
                SELECT
                    employee_name AS "ФИО Члена экипажа",
                    brigade_name AS "Название бригады",
                    DATE_PART('year', AGE(CURRENT_DATE, birth_date::date)) AS "Возраст",
                    salary AS "Оклад ($)",
                    COUNT(*) OVER () AS "Всего сотрудников в выборке",
                    SUM(salary::numeric) OVER (PARTITION BY brigade_name) AS "Фонд з/п бригады"
                FROM workers;
            """
            inst_id_2 = instance_dict.get(sel_inst_2) if sel_inst_2 != "Все доступные рейсы" else None
            df_2 = run_query(sql_2, (sel_inst_2, inst_id_2))
            if df_2 is not None and not df_2.empty:
                st.dataframe(df_2, use_container_width=True, hide_index=True)
            else:
                st.info("Информация по составу бригад не найдена.")

        with st.expander("3. Медицинские проверки пилотного состава"):
            use_year_filter = st.checkbox("Фильтровать по конкретному году", value=False, key="an_3_use_year")
            check_year = st.number_input("Отчетный год прохождения осмотра:", min_value=2000, max_value=2100,
                                         value=2026,
                                         disabled=not use_year_filter, key="an_3_year")
            v_status = st.selectbox("Фильтр по статусу допуска:", ["Все", "ПРОЙДЕН", "НЕ ПРОЙДЕН"], key="an_3_status")

            sql_3 = """
                WITH summary AS (
                    SELECT 
                        vp.employee_name AS "ФИО Пилота",
                        vp.license_number AS "№ Лицензии",
                        vp.flight_hours AS "Налет (часов)",
                        CASE 
                            WHEN mc.check_id IS NULL THEN 'НЕ ПРОЙДЕН'
                            ELSE 'ПРОЙДЕН'
                        END AS medical_status,
                        COUNT(*) OVER() AS total_pilots
                    FROM Pilot p
                    JOIN vw_pilots vp ON vp.employee_id = p.employee_id
                    LEFT JOIN MedicalCheck mc 
                        ON mc.pilot_id = p.employee_id
                       AND (%s = FALSE OR EXTRACT(YEAR FROM mc.check_date::date) = %s)
                )
                SELECT 
                    "ФИО Пилота", "№ Лицензии", "Налет (часов)",
                    CASE WHEN medical_status = 'ПРОЙДЕН' THEN 'ПРОЙДЕН ДЕЙСТВИТЕЛЕН' ELSE 'НЕ ПРОЙДЕН' END AS "Статус медосмотра",
                    total_pilots AS "Всего пилотов в штате"
                FROM summary
                WHERE (%s = 'Все' OR medical_status = %s);
            """
            df_3 = run_query(sql_3, (use_year_filter, check_year, v_status, v_status))
            if df_3 is not None and not df_3.empty:
                st.dataframe(df_3, use_container_width=True, hide_index=True)
            else:
                st.info("Информация о пилотах не найдена.")

        with st.expander("4. Наличие свободных ВС в порту базирования"):
            sel_air_4 = st.selectbox("Аэропорт нахождения самолета:", ["Все аэропорты"] + list(airport_dict.keys()),
                                     key="an_4_air")

            sql_4 = """
                SELECT
                    va.board_number AS "Бортовой номер",
                    va.model_name AS "Модель самолета",
                    va.capacity AS "Вместимость (пассажиров)",
                    COUNT(fi_all.instance_id) AS "Всего совершенных рейсов"
                FROM Aircraft a
                JOIN vw_aircrafts va ON va.aircraft_id = a.aircraft_id
                LEFT JOIN FlightInstance fi_all ON fi_all.aircraft_id = a.aircraft_id
                LEFT JOIN LATERAL (
                    SELECT f.origin_id
                    FROM FlightInstance fi
                    JOIN Flight f ON f.flight_id = fi.flight_id
                    WHERE fi.aircraft_id = a.aircraft_id AND fi.departure_datetime > CURRENT_TIMESTAMP
                    ORDER BY fi.departure_datetime LIMIT 1
                ) next_flight ON TRUE
                LEFT JOIN LATERAL (
                    SELECT f.destination_id
                    FROM FlightInstance fi
                    JOIN Flight f ON f.flight_id = fi.flight_id
                    WHERE fi.aircraft_id = a.aircraft_id AND fi.arrival_datetime <= CURRENT_TIMESTAMP
                    ORDER BY fi.arrival_datetime DESC LIMIT 1
                ) last_flight ON TRUE
                GROUP BY va.board_number, va.model_name, va.capacity, a.aircraft_id, next_flight.origin_id, last_flight.destination_id
                HAVING NOT EXISTS (
                    SELECT 1 FROM FlightInstance fi2 
                    WHERE fi2.aircraft_id = a.aircraft_id 
                      AND CURRENT_TIMESTAMP BETWEEN fi2.departure_datetime AND fi2.arrival_datetime
                )
                AND (%s = 'Все аэропорты' OR COALESCE(next_flight.origin_id, last_flight.destination_id) = %s);
            """
            air_id_4 = airport_dict.get(sel_air_4) if sel_air_4 != "Все аэропорты" else None
            df_4 = run_query(sql_4, (sel_air_4, air_id_4))
            if df_4 is not None and not df_4.empty:
                st.dataframe(df_4, use_container_width=True, hide_index=True)
            else:
                st.info("Нет свободных воздушных судов, подходящих под условия.")

        with st.expander("5. Интенсивность ТО и ремонтов парка ВС"):
            use_date_filter_5 = st.checkbox("Фильтровать по временному интервалу", value=False, key="an_5_use_dates")
            c1, c2 = st.columns(2)
            with c1:
                start_date_5 = st.date_input("Начало анализируемого периода:", value=date(2025, 1, 1),
                                             disabled=not use_date_filter_5, key="an_5_start")
            with c2:
                end_date_5 = st.date_input("Конец анализируемого периода:", value=date(2025, 12, 31),
                                           disabled=not use_date_filter_5, key="an_5_end")

            sql_5 = """
                SELECT 
                    va.board_number AS "Бортовой номер",
                    va.model_name AS "Тип ВС",
                    (
                        SELECT COUNT(*) 
                        FROM TechnicalInspection ti 
                        WHERE ti.aircraft_id = a.aircraft_id 
                          AND (%s = FALSE OR ti.inspection_date BETWEEN %s AND %s)
                    ) AS "Кол-во тех-осмотров",
                    (
                        SELECT COUNT(*) 
                        FROM Repair r 
                        WHERE r.aircraft_id = a.aircraft_id
                          AND (%s = FALSE OR r.start_date >= %s)
                    ) AS "Кол-во проведенных ремонтов"
                FROM Aircraft a
                JOIN vw_aircrafts va ON va.aircraft_id = a.aircraft_id;
            """
            df_5 = run_query(sql_5, (use_date_filter_5, start_date_5, end_date_5, use_date_filter_5, start_date_5))
            if df_5 is not None and not df_5.empty:
                st.dataframe(df_5, use_container_width=True, hide_index=True)
            else:
                st.info("Данные по обслуживанию отсутствуют.")

    with st.expander("6. Мониторинг длительных рейсов на выбранном направлении"):
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            origin_lbl = st.selectbox("Пункт отправления:", ["Все"] + list(airport_dict.keys()), key="an_6_orig")
        with col2:
            dest_lbl = st.selectbox("Пункт прибытия:", ["Все"] + list(airport_dict.keys()), key="an_6_dest")
        with col3:
            hours_limit = st.number_input("Длительность полета от (часов, 0 — без лимита):", min_value=0,
                                          max_value=24,
                                          value=0, key="an_6_hours")
        with col4:
            price_limit = st.number_input("Минимальная стоимость билета ($, 0 — без лимита):", min_value=0,
                                          max_value=10000, value=0, key="an_6_price")

        sql_6 = """
            SELECT 
                f.flight_number AS "Номер рейса", 
                ao.name AS "Аэропорт отправления", 
                ad.name AS "Аэропорт прибытия", 
                fi.departure_datetime AS "Дата/Время вылета", 
                fi.arrival_datetime AS "Дата/Время прилета", 
                (fi.actual_arrival - fi.actual_departure) AS "Фактическое время в пути",
                f.price AS "Базовая цена ($)", 
                COUNT(*) OVER() AS "Всего подходящих рейсов"
            FROM FlightInstance fi
            JOIN Flight f ON f.flight_id = fi.flight_id
            JOIN Airports ao ON ao.airport_id = f.origin_id
            JOIN Airports ad ON ad.airport_id = f.destination_id
            WHERE (%s = 'Все' OR f.origin_id = %s) 
              AND (%s = 'Все' OR f.destination_id = %s)
              AND (%s = 0 OR (fi.actual_arrival - fi.actual_departure) >= %s * INTERVAL '1 hour')
              AND (%s = 0 OR f.price >= %s);
        """
        org_id = airport_dict.get(origin_lbl) if origin_lbl != "Все" else None
        dst_id = airport_dict.get(dest_lbl) if dest_lbl != "Все" else None

        df_6 = run_query(sql_6,
                         (origin_lbl, org_id, dest_lbl, dst_id, hours_limit, hours_limit, price_limit, price_limit))
        if df_6 is not None and not df_6.empty:
            st.dataframe(df_6, use_container_width=True, hide_index=True)
        else:
            st.info("Нет выполненных рейсов, подходящих под данные условия.")

    with st.expander("7. Заполняемость кресел (Анализ неиспользованных мест)"):
        st.caption("Показывает реальные бортовые номера и номера рейсов для оценки упущенной прибыли.")

        flight_list = run_query("SELECT DISTINCT flight_number FROM Flight ORDER BY flight_number;")
        flight_options = ["Все рейсы"]
        if flight_list is not None and not flight_list.empty:
            flight_options += flight_list['flight_number'].tolist()

        status_list = run_query("SELECT name FROM FlightStatus ORDER BY status_id;")
        status_options = ["Все статусы"]
        if status_list is not None and not status_list.empty:
            status_options += status_list['name'].tolist()

        col1, col2 = st.columns(2)
        with col1:
            sel_flight_7 = st.selectbox("Ограничить выборку конкретным рейсом:", flight_options, key="an_7_fl")
        with col2:
            sel_status_7 = st.selectbox("Статус выполнения рейса:", status_options, key="an_7_status")

        sql_7 = """
            SELECT 
                f.flight_number AS "Номер рейса",
                va.board_number AS "Бортовой номер самолета",
                fs.name AS "Статус рейса",
                at.capacity AS "Всего посадочных мест",
                COUNT(t.ticket_id) FILTER (WHERE t.status_id IN (1,2)) AS "Продано билетов (мест)",
                at.capacity - COUNT(t.ticket_id) FILTER (WHERE t.status_id IN (1,2)) AS "Осталось свободных кресел",
                ROUND(
                    (at.capacity - COUNT(t.ticket_id) FILTER (WHERE t.status_id IN (1,2)))::NUMERIC 
                    / at.capacity * 100, 
                    2
                ) AS "%% Свободных мест от объема борта"
            FROM FlightInstance fi
            JOIN Flight f ON f.flight_id = fi.flight_id
            JOIN FlightStatus fs ON fs.status_id = fi.status_id
            JOIN Aircraft a ON a.aircraft_id = fi.aircraft_id
            JOIN vw_aircrafts va ON va.aircraft_id = a.aircraft_id
            JOIN AircraftType at ON at.type_id = a.type_id
            LEFT JOIN Ticket t ON t.instance_id = fi.instance_id
            WHERE (CAST(%s AS VARCHAR) = 'Все рейсы' OR f.flight_number = CAST(%s AS VARCHAR))
              AND (CAST(%s AS VARCHAR) = 'Все статусы' OR fs.name = CAST(%s AS VARCHAR))
            GROUP BY f.flight_number, va.board_number, fs.name, at.capacity, fi.instance_id;
        """

        df_7 = run_query(sql_7, (
            str(sel_flight_7), str(sel_flight_7),
            str(sel_status_7), str(sel_status_7)
        ))

        if df_7 is not None and not df_7.empty:
            st.dataframe(df_7, use_container_width=True, hide_index=True)
        else:
            st.info("Информация по заполненности рейсов с выбранными критериями отсутствует.")

    if user_role != "cashier":

        with st.expander("8. Возвраты билетов в период задержки рейсов"):
            reason_list = run_query("SELECT DISTINCT delay_reason FROM FlightInstance WHERE delay_reason IS NOT NULL;")
            reason_options = ["Все причины задержек"] + reason_list[
                'delay_reason'].tolist() if reason_list is not None else ["Все причины задержек"]
            sel_reason_8 = st.selectbox("Фильтр по причине задержки:", reason_options, key="an_8_reason")

            sql_8 = """
                SELECT 
                    f.flight_number AS "Номер рейса",
                    fi.departure_datetime AS "Плановое время вылета",
                    fi.delay_reason AS "Официальная причина задержки",
                    COUNT(t.ticket_id) FILTER (
                        WHERE t.refund_date BETWEEN fi.departure_datetime AND fi.actual_departure
                    ) AS "Кол-во сданных билетов за период опоздания"
                FROM FlightInstance fi
                JOIN Flight f ON f.flight_id = fi.flight_id
                LEFT JOIN Ticket t ON t.instance_id = fi.instance_id
                WHERE fi.status_id = 2
                  AND (%s = 'Все причины задержек' OR fi.delay_reason = %s)
                GROUP BY f.flight_number, fi.departure_datetime, fi.delay_reason, fi.instance_id;
            """
            df_8 = run_query(sql_8, (sel_reason_8, sel_reason_8))
            if df_8 is not None and not df_8.empty:
                st.dataframe(df_8, use_container_width=True, hide_index=True)
            else:
                st.info("Нет активных зафиксированных задержек рейсов с заданными фильтрами.")

        with st.expander("9. Сводные показатели по маршрутам и категориям"):
            sel_cat_9 = st.selectbox("Фильтр по категориям полетов:", ["Все категории"] + list(cat_dict.keys()),
                                     key="an_9_cat")

            sql_9 = """
                WITH base AS (
                    SELECT 
                        f.flight_number, ao.name AS origin_airport, 
                        ad.name AS destination_airport, fc.name AS flight_category, 
                        f.price, fi.instance_id, t.cnt, f.category_id
                    FROM Flight f
                    JOIN FlightInstance fi ON fi.flight_id = f.flight_id
                    JOIN FlightCategory fc ON fc.category_id = f.category_id
                    JOIN Airports ao ON ao.airport_id = f.origin_id
                    JOIN Airports ad ON ad.airport_id = f.destination_id
                    LEFT JOIN (
                        SELECT instance_id, COUNT(*) AS cnt 
                        FROM Ticket 
                        GROUP BY instance_id
                    ) t ON t.instance_id = fi.instance_id
                )
                SELECT 
                    flight_number AS "Номер рейса", 
                    origin_airport AS "Аэропорт отправления", 
                    destination_airport AS "Аэропорт прибытия", 
                    flight_category AS "Категория перелета", 
                    price AS "Стоимость билета ($)",
                    COUNT(DISTINCT instance_id) AS "Выполнено вылетов (кол-во)",
                    ROUND(AVG(COALESCE(cnt,0)), 1) AS "Среднее кол-во пассажиров на борт"
                FROM base
                WHERE (%s = 'Все категории' OR category_id = %s)
                GROUP BY flight_number, origin_airport, destination_airport, flight_category, price
            """
            cat_id_9 = cat_dict.get(sel_cat_9) if sel_cat_9 != "Все категории" else None
            df_9 = run_query(sql_9, (sel_cat_9, cat_id_9))
            if df_9 is not None and not df_9.empty:
                st.dataframe(df_9, use_container_width=True, hide_index=True)
            else:
                st.info("Маршруты не найдены.")

        with st.expander("10. Статистика типов ВС на направлениях"):
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                c_lbl = st.selectbox("Категория полета:", ["Все"] + list(cat_dict.keys()), key="an_10_c")
            with col2:
                o_lbl = st.selectbox("Аэропорт вылета:", ["Все"] + list(airport_dict.keys()), key="an_10_o")
            with col3:
                d_lbl = st.selectbox("Аэропорт назначения:", ["Все"] + list(airport_dict.keys()), key="an_10_d")
            with col4:
                t_lbl = st.selectbox("Модель лайнера:", ["Все"] + list(type_dict.keys()), key="an_10_t")

            sql_10 = """
                SELECT 
                    fc.name AS "Категория рейса",
                    at.model_name AS "Наименование модели самолета",
                    COUNT(fi.instance_id) AS "Всего осуществлено полетов"
                FROM Flight f
                JOIN FlightCategory fc ON fc.category_id = f.category_id
                JOIN FlightInstance fi ON fi.flight_id = f.flight_id
                JOIN Aircraft a ON a.aircraft_id = fi.aircraft_id
                JOIN AircraftType at ON at.type_id = a.type_id
                WHERE (%s = 'Все' OR f.category_id = %s)
                  AND (%s = 'Все' OR f.origin_id = %s)
                  AND (%s = 'Все' OR f.destination_id = %s)
                  AND (%s = 'Все' OR at.type_id = %s)
                GROUP BY fc.name, at.model_name;
            """
            df_10 = run_query(sql_10, (
                c_lbl, cat_dict.get(c_lbl),
                o_lbl, airport_dict.get(o_lbl),
                d_lbl, airport_dict.get(d_lbl),
                t_lbl, type_dict.get(t_lbl)
            ))
            if df_10 is not None and not df_10.empty:
                st.dataframe(df_10, use_container_width=True, hide_index=True)
            else:
                st.info("Для данной комбинации параметров вылетов в системе не найдено.")

        with st.expander("11. Демография и багаж пассажиров конкретного рейса"):
            sel_inst_11 = st.selectbox("Выберите интересующий рейс:",
                                       ["Все рейсы из расписания"] + list(instance_dict.keys()), key="an_11_inst")
            use_date_filter_11 = st.checkbox("Фильтровать по конкретной дате вылета", value=False, key="an_11_use_date")
            flight_date_11 = st.date_input("Дата отправления:", value=date(2026, 4, 1), disabled=not use_date_filter_11,
                                           key="an_11_date")

            sql_11 = """
                SELECT 
                    vp.passenger_name AS "ФИО Пассажира",
                    vp.passport_number AS "Номер паспорта",
                    vp.sex AS "Пол",
                    DATE_PART('year', AGE(CURRENT_DATE, vp.birth_date::date)) AS "Возраст пассажира",
                    COUNT(b.baggage_id) AS "Количество мест багажа",
                    CASE WHEN vp.foreign_passport_number IS NOT NULL AND vp.foreign_passport_number <> 'Отсутствует' THEN 'Да' ELSE 'Нет' END AS "Международный загранпаспорт"
                FROM Ticket t
                JOIN vw_passengers vp ON vp.passenger_id = t.passenger_id
                LEFT JOIN Baggage b ON b.ticket_id = t.ticket_id
                JOIN FlightInstance fi ON fi.instance_id = t.instance_id
                WHERE (%s = 'Все рейсы из расписания' OR fi.instance_id = %s)
                  AND (%s = FALSE OR fi.departure_datetime::date = %s)
                GROUP BY vp.passenger_name, vp.passport_number, vp.sex, vp.birth_date, vp.foreign_passport_number;
            """
            inst_id_11 = instance_dict.get(sel_inst_11) if sel_inst_11 != "Все рейсы из расписания" else None
            df_11 = run_query(sql_11, (sel_inst_11, inst_id_11, use_date_filter_11, flight_date_11))
            if df_11 is not None and not df_11.empty:
                st.dataframe(df_11, use_container_width=True, hide_index=True)
            else:
                st.info("Пассажиры или зарегистрированный багаж на выбранные критерии отсутствуют.")

    with st.expander("12. Онлайн-карта занятости пассажирских кресел"):
        if instance_dict:
            sel_inst_12 = st.selectbox("Выберите активный авиарейс для визуализации мест:",
                                       list(instance_dict.keys()), key="an_12_inst")

            sql_12 = """
                WITH seat_map AS (
                    SELECT 
                        fi.instance_id,
                        (row_num::text || seat_letter.letter) AS seat_number
                    FROM FlightInstance fi
                    JOIN Aircraft a      ON a.aircraft_id = fi.aircraft_id
                    JOIN AircraftType at ON at.type_id = a.type_id
                    CROSS JOIN generate_series(1, at.capacity / 6) AS row_num
                    CROSS JOIN (VALUES ('A'),('B'),('C'),('D'),('E'),('F')) AS seat_letter(letter)
                    WHERE fi.instance_id = %s
                ),
                occupied AS (
                    SELECT instance_id, TRIM(seat_number) AS seat_number
                    FROM Ticket
                    WHERE status_id IN (1, 2)
                )
                SELECT 
                    s.seat_number AS "Номер посадочного места",
                    CASE 
                        WHEN o.seat_number IS NULL THEN 'СВОБОДНО'
                        ELSE 'ЗАНЯТО'
                    END AS "Статус кресла"
                FROM seat_map s
                LEFT JOIN occupied o 
                    ON o.instance_id = s.instance_id
                   AND TRIM(o.seat_number) = s.seat_number
                ORDER BY length(s.seat_number), s.seat_number;
            """
            df_12 = run_query(sql_12, (instance_dict[sel_inst_12],))
            if df_12 is not None and not df_12.empty:
                def color_seats(val):
                    color = '#D4EDDA' if val == 'СВОБОДНО' else '#F8D7DA'
                    return f'background-color: {color}; color: black; font-weight: bold;'

                st.dataframe(df_12.style.map(color_seats, subset=['Статус кресла']), use_container_width=True,
                             hide_index=True)
            else:
                st.info("Не удалось построить интерактивную карту мест для выбранного типа борта.")

    if user_role != "cashier":
        with st.expander("13. Гендерно-демографический анализ возвратов билетов"):
            v_sex_13 = st.selectbox("Ограничить выборку по полу:", ["Все группы", "Мужской", "Женский"],
                                    key="an_13_sex")

            sql_13 = """
                WITH group_refunds AS (
                    SELECT 
                        f.flight_number AS "Номер авиарейса",
                        COUNT(t.ticket_id) AS "Кол-во оформленных возвратов",
                        ROUND(AVG(DATE_PART('year', AGE(CURRENT_DATE, p.birth_date::date)))::numeric, 1) AS "Средний возраст отказавшихся",
                        CASE WHEN p.sex = 'M' THEN 'Мужской' ELSE 'Женский' END AS sex_group
                    FROM Ticket t
                    JOIN Passenger p ON p.passenger_id = t.passenger_id
                    JOIN FlightInstance fi ON fi.instance_id = t.instance_id
                    JOIN Flight f ON f.flight_id = fi.flight_id
                    WHERE t.refund_date IS NOT NULL
                    GROUP BY f.flight_number, p.sex
                )
                SELECT "Номер авиарейса", "Кол-во оформленных возвратов", "Средний возраст отказавшихся", sex_group AS "Гендерная группа пассажиров"
                FROM group_refunds
                WHERE (%s = 'Все группы' OR sex_group = %s);
            """
            df_13 = run_query(sql_13, (v_sex_13, v_sex_13))
            if df_13 is not None and not df_13.empty:
                st.dataframe(df_13, use_container_width=True, hide_index=True)
            else:
                st.info("Данные по возвратам билетов в базе отсутствуют.")