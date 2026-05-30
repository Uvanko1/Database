import streamlit as st
import dictionaries as dicts
from db_service import run_query, execute_dml


def show_procedures_page():
    st.title("Системные процедуры, триггеры и бизнес-логика")
    st.markdown(
        "Панель управления серверной логикой СУБД. Позволяет запускать хранимые процедуры "
        "и отслеживать правила автоматических триггеров."
    )

    tab1 = st.tabs(["Вызов хранимых процедур"])[0]

    with tab1:
        st.subheader("Исполняемые бизнес-скрипты")

        emp_dict = dicts.get_employee_dict()

        with st.expander("1. Массовый перевод пилотов без актуального медосмотра", expanded=True):
            st.caption(
                "Находит всех пилотов, у которых нет пройденного медосмотра за последний год, "
                "автоматически исключает их из состава рабочих бригад и переводит на выбранную "
                "НАЗЕМНУЮ специализацию и новый департамент."
            )

            spec_dict = dicts.get_specialization_dict()
            dept_dict = dicts.get_department_dict()

            if spec_dict and dept_dict:
                safe_specs = {
                    k: v for k, v in spec_dict.items()
                    if "пилот" not in k.lower() and "лётч" not in k.lower() and "команд" not in k.lower()
                }

                safe_depts = {
                    k: v for k, v in dept_dict.items()
                    if "лётн" not in k.lower() and "экипаж" not in k.lower() and "полёт" not in k.lower()
                }

                col_spec, col_dept = st.columns(2)

                with col_spec:
                    if safe_specs:
                        chosen_spec = st.selectbox(
                            "Выберите новую НАЗЕМНУЮ специальность:",
                            list(safe_specs.keys()),
                            key="proc_reassign_spec"
                        )
                    else:
                        st.error("Нет доступных наземных специальностей.")
                        chosen_spec = None

                with col_dept:
                    if safe_depts:
                        chosen_dept = st.selectbox(
                            "Выберите новый НАЗЕМНЫЙ департамент:",
                            list(safe_depts.keys()),
                            key="proc_reassign_dept"
                        )
                    else:
                        st.error("Нет доступных наземных департаментов.")
                        chosen_dept = None

                if chosen_spec and chosen_dept:
                    if st.button("Запустить перевод пилотов", key="btn_reassign"):
                        spec_id = safe_specs[chosen_spec]
                        dept_id = safe_depts[chosen_dept]

                        if execute_dml("CALL sp_reassign_pilots_without_medical(%s, %s);", (spec_id, dept_id)):
                            st.success(
                                f"Процедура выполнена успешно! Пилоты исключены из бригад "
                                f"и переведены в наземный отдел '{chosen_dept}' на должность '{chosen_spec}'."
                            )
                else:
                    st.button("⚡ Запустить перевод пилотов", key="btn_reassign_disabled", disabled=True)
            else:
                st.warning("Справочники специализаций или департаментов пусты.")

        with st.expander("2. Автоматическая отмена недозагруженных авиарейсов"):
            st.caption(
                "Анализирует рейсы, вылетающие в ближайшие N часов. Если количество проданных билетов "
                "меньше установленного минимума для конкретного маршрута (min_ticket_count), "
                "процедура автоматически переводит рейс в статус 'Отменен' с указанием упущенной выгоды."
            )
            hours_param = st.slider(
                "Критический интервал до вылета (в часах):",
                min_value=1, max_value=168, value=24,
                key="proc_cancel_hours"
            )
            if st.button("Начать аудит заполняемости рейсов", key="btn_cancel_flights"):
                if execute_dml("CALL sp_cancel_underbooked_flights(%s);", (hours_param,)):
                    st.success("Проверка завершена. Недозагруженные рейсы успешно отменены СУБД.")

        with st.expander("3. Инспекционный контроль и допуск пассажира на посадку"):
            st.caption(
                "Проверяет условия допуска пассажира на рейс. В список выводятся только те пассажиры, "
                "которые еще не проходили контроль или получили отказ в прошлый раз. "
                "Проверку могут осуществлять только сотрудники службы безопасности."
            )

            if "boarding_status" in st.session_state:
                status = st.session_state.boarding_status
                if status["passed"]:
                    st.success(
                        f"[Билет №{status['ticket_id']}] ПАССАЖИР УСПЕШНО ДОПУЩЕН НА БОРТ! Запись добавлена в CheckPassenger.")
                else:
                    st.error(
                        f"[Билет №{status['ticket_id']}] ОТКАЗ В ПОСАДКЕ! У пассажира отсутствует международный загранпаспорт.")
                del st.session_state.boarding_status

            col1, col2 = st.columns(2)

            with col1:
                available_tickets_df = run_query("""
                    SELECT t.ticket_id, vp.passenger_name, f.flight_number
                    FROM Ticket t
                    JOIN vw_passengers vp ON vp.passenger_id = t.passenger_id
                    JOIN FlightInstance fi ON fi.instance_id = t.instance_id
                    JOIN Flight f ON f.flight_id = fi.flight_id
                    WHERE t.status_id IN (1, 2)
                      AND NOT EXISTS (
                          SELECT 1 
                          FROM CheckPassenger cp 
                          WHERE cp.ticket_id = t.ticket_id 
                            AND cp.passed = true
                      )
                    ORDER BY f.flight_number, vp.passenger_name;
                """)

                ticket_options = {}
                if available_tickets_df is not None and not available_tickets_df.empty:
                    ticket_options = {
                        f"Рейс {row['flight_number']} | {row['passenger_name']} (Билет №{row['ticket_id']})": row[
                            'ticket_id']
                        for _, row in available_tickets_df.iterrows()
                    }

                chosen_ticket = st.selectbox(
                    "Выберите билет / пассажира:",
                    options=list(ticket_options.keys()) if ticket_options else ["Нет пассажиров для проверки"],
                    key="proc_chk_ticket"
                )

            with col2:
                security_staff_df = run_query("""
                    SELECT employee_id, employee_name 
                    FROM vw_employees 
                    WHERE LOWER(TRIM(specialization)) LIKE '%служб%безопасн%' 
                       OR LOWER(TRIM(specialization)) LIKE '%инспект%'
                    ORDER BY employee_name;
                """)

                inspector_options = {}
                if security_staff_df is not None and not security_staff_df.empty:
                    inspector_options = {
                        f"🕵️‍♂️ {row['employee_name']} (ID: {row['employee_id']})": row['employee_id']
                        for _, row in security_staff_df.iterrows()
                    }

                chosen_inspector = st.selectbox(
                    "Кто проводит проверку (инспектор):",
                    options=list(inspector_options.keys()) if inspector_options else ["Нет доступных инспекторов СБ"],
                    key="proc_chk_inspector"
                )

            if ticket_options and inspector_options:
                if st.button("Выполнить предполётный контроль (Boarding Check)", key="btn_check_boarding"):
                    t_id = ticket_options[chosen_ticket]
                    i_id = inspector_options[chosen_inspector]

                    res_df = run_query("SELECT fn_check_passenger_boarding(%s, %s) AS passed;", (t_id, i_id))
                    if res_df is not None and not res_df.empty:
                        is_passed = bool(res_df.iloc[0, 0])

                        st.session_state.boarding_status = {
                            "ticket_id": t_id,
                            "passed": is_passed
                        }
                        st.rerun()
            else:
                st.button("Выполнить предполётный контроль (Boarding Check)", key="btn_check_boarding_disabled",
                          disabled=True)

        with st.expander("4. Назначение руководителя подразделения (отдела)"):
            st.caption(
                "Устанавливает сотрудника начальником отдела (`head_id`). Предварительно "
                "проверяет, принадлежит ли данный сотрудник выбранному подразделению."
            )
            c1, c2 = st.columns(2)
            with c1:
                dept_dict = dicts.get_department_dict()
                chosen_dept = st.selectbox("Выберите отдел:", list(dept_dict.keys()) if dept_dict else ["Нет отделов"],
                                           key="proc_head_dept")
            with c2:
                chosen_head = st.selectbox("Выберите сотрудника на должность главы:",
                                           list(emp_dict.keys()) if emp_dict else ["Нет сотрудников"],
                                           key="proc_head_emp")

            if dept_dict and emp_dict:
                if st.button("Утвердить руководителя", key="btn_set_head"):
                    d_id = dept_dict[chosen_dept]
                    e_id = emp_dict[chosen_head]
                    if execute_dml("CALL sp_set_department_head(%s, %s);", (d_id, e_id)):
                        st.success(f"Сотрудник успешно назначен начальником отдела '{chosen_dept}'.")

        with st.expander("5. Комплектование летных и технических бригад"):
            st.caption(
                "Добавляет сотрудника в состав рабочей бригады. Строго проверяет "
                "правило: отдел сотрудника должен совпадать с отделом самой бригады."
            )
            cx, cy = st.columns(2)
            with cx:
                brig_dict = dicts.get_brigade_dict()
                chosen_brig = st.selectbox("Выберите рабочую бригаду:",
                                           list(brig_dict.keys()) if brig_dict else ["Нет бригад"], key="proc_brig_b")
            with cy:
                chosen_worker = st.selectbox("Выберите сотрудника для включения:",
                                             list(emp_dict.keys()) if emp_dict else ["Нет сотрудников"],
                                             key="proc_brig_w")

            if brig_dict and emp_dict:
                if st.button("Добавить сотрудника в бригаду", key="btn_add_to_brigade"):
                    b_id = brig_dict[chosen_brig]
                    w_id = emp_dict[chosen_worker]
                    if execute_dml("CALL sp_add_to_brigade(%s, %s);", (b_id, w_id)):
                        st.success("Сотрудник успешно включен в состав бригады.")