import streamlit as st
from datetime import datetime, date
from db_service import run_query, execute_dml
from table_config import TABLES_CONFIG
import dictionaries as dicts

DICTIONARY_MAPPING = {
    "emp_list": dicts.get_employee_dict,
    "dept_list": dicts.get_department_dict,
    "spec_list": dicts.get_specialization_dict,
    "airport_list": dicts.get_airport_dict,
    "brigade_list": dicts.get_brigade_dict,
    "type_list": dicts.get_aircraft_type_dict,
    "aircraft_list": dicts.get_aircraft_dict,
    "flight_list": dicts.get_flight_dict,
    "instance_list": dicts.get_instance_dict,
    "passenger_list": dicts.get_passenger_dict,
    "ticket_list": dicts.get_ticket_dict,
    "agency_list": dicts.get_agency_dict,
    "tstatus_list": dicts.get_ticket_status_dict,
    "fstatus_list": dicts.get_flight_status_dict,
    "category_list": dicts.get_flight_category_dict,
    "prep_type_list": dicts.get_preparation_type_dict,
}

NULLABLE_FIELDS = [
    "middle_name", "foreign_passport_number", "agency_id", "transfer_point",
    "actual_departure", "actual_arrival", "delay_reason", "end_date", "refund_date"
]

SELECTOR_MAP = {
    "Specializations": "spec_list", "FlightCategory": "category_list", "FlightStatus": "fstatus_list",
    "TicketStatus": "tstatus_list", "Airports": "airport_list", "Department": "dept_list",
    "Employee": "emp_list", "Brigade": "brigade_list", "AircraftType": "type_list",
    "Aircraft": "aircraft_dict", "Flight": "flight_list", "FlightInstance": "instance_list",
    "Passenger": "passenger_list", "Ticket": "ticket_list"
}


def clean_val(val):
    if hasattr(val, "item"):
        return val.item()
    return val


def get_lookup(table, pk_cols):
    if not pk_cols:
        return {}
    if table in SELECTOR_MAP and SELECTOR_MAP[table] in DICTIONARY_MAPPING:
        return DICTIONARY_MAPPING[SELECTOR_MAP[table]]()

    display_sql = TABLES_CONFIG.get(table, {}).get("display_sql", f"SELECT * FROM {table}")

    df = run_query(f"{display_sql} LIMIT 200;")
    if df is None or df.empty:
        df = run_query(f"SELECT * FROM {table} LIMIT 200;")

    if df is None or df.empty:
        return {}

    df_raw = run_query(f"SELECT * FROM {table} LIMIT 200;")
    if df_raw is None or df_raw.empty:
        return {}

    lookup = {}
    for idx, row_raw in df_raw.iterrows():
        if idx < len(df):
            row_view = df.iloc[idx]

            view_parts = []
            for col in df.columns:
                if not str(col).endswith('_id'):
                    val = row_view[col]
                    if val is None or str(val).strip() in ["None", "NaN", "NaT", "<NA>", ""]:
                        view_parts.append("Отсутствует")
                    else:
                        view_parts.append(str(val).strip())

            if not view_parts:
                for col in df.columns:
                    val = row_view[col]
                    if val is None or str(val).strip() in ["None", "NaN", "NaT", ""]:
                        view_parts.append("Отсутствует")
                    else:
                        view_parts.append(str(val).strip())

            label = " | ".join(view_parts)
        else:
            raw_parts = []
            for col in df_raw.columns:
                val = row_raw[col]
                if val is None or str(val).strip() in ["None", "NaN", "NaT", ""]:
                    raw_parts.append("Отсутствует")
                else:
                    raw_parts.append(str(val).strip())
            label = " | ".join(raw_parts)

        if len(pk_cols) == 1:
            lookup[label] = clean_val(row_raw[pk_cols[0]])
        else:
            lookup[label] = tuple(clean_val(row_raw[c]) for c in pk_cols)

    return lookup


def set_now_callback(target_key):
    st.session_state[target_key] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def show_crud_page():
    st.title("Автоматизированная панель управления CRUD")

    user_role = st.session_state.get("user_role", "cashier")

    CASHIER_TABLES = ["Passenger", "Ticket", "Baggage", "CheckPassenger", "TicketStatus"]
    MANAGER_RESTRICTED = ["Specializations", "FlightCategory", "TicketStatus", "Agency"]

    if user_role == "cashier":
        available_tables = [t for t in TABLES_CONFIG.keys() if t in CASHIER_TABLES]
        st.info("Режим кассира: доступно редактирование только клиентских данных, багажа и билетов.")
    elif user_role == "manager":
        available_tables = [t for t in TABLES_CONFIG.keys() if t not in MANAGER_RESTRICTED]
    else:
        available_tables = list(TABLES_CONFIG.keys())

    if not available_tables:
        st.warning("У вас нет доступных таблиц для редактирования.")
        st.stop()

    RU_ENTITY_NAMES = {
        "Specializations": "Специализации сотрудников",
        "FlightCategory": "Категории рейсов",
        "FlightStatus": "Статусы вылетов",
        "TicketStatus": "Статусы билетов",
        "Airports": "Аэропорты",
        "Department": "Отделы компании",
        "Employee": "Сотрудники",
        "Pilot": "Пилоты",
        "Technician": "Авиатехники",
        "Dispatcher": "Авиадиспетчеры",
        "Cashier": "Кассиры",
        "SecurityStaff": "Служба безопасности",
        "Brigade": "Бригады",
        "BrigadeMember": "Состав экипажей и бригад",
        "AircraftType": "Типы и модели самолетов",
        "Aircraft": "Воздушные суда (Борта)",
        "AircraftBrigade": "Закрепление бригад за ВС",
        "TechnicalInspection": "Технические осмотры ВС",
        "Repair": "Ремонтные работы ВС",
        "MedicalCheck": "Медицинский контроль пилотов",
        "Flight": "Маршруты рейсов",
        "FlightInstance": "Вылеты (Экземпляры рейсов)",
        "FlightCrew": "Назначение экипажей на вылеты",
        "Passenger": "Пассажиры",
        "Agency": "Агентства продаж",
        "Ticket": "Авиабилеты",
        "Baggage": "Оформленный багаж",
        "FlightPreparation": "Предполетная подготовка ВС",
        "CheckPassenger": "Регистрация пассажиров"
    }

    chosen_entity = st.selectbox(
        "Выберите таблицу/сущность для работы:",
        available_tables,
        format_func=lambda x: RU_ENTITY_NAMES.get(x, x)
    )
    cfg = TABLES_CONFIG[chosen_entity]
    labels_map = cfg.get("labels", {})

    st.markdown(f"#### Текущие данные")
    df_data = run_query(cfg["display_sql"])

    if df_data is not None and not df_data.empty:
        cols_to_hide_raw = [c for c in df_data.columns if str(c).endswith('_id') or str(c).endswith('_pk')]
        cols_to_hide = [labels_map.get(c, c) for c in cols_to_hide_raw]
        df_data.insert(0, "№ п/п", range(1, len(df_data) + 1))
        rename_dict = {col: labels_map.get(col, col) for col in df_data.columns if col != "№ п/п"}
        df_pretty = df_data.rename(columns=rename_dict)
        st.dataframe(df_pretty, use_container_width=True, hide_index=True,
                     column_order=[c for c in df_pretty.columns if c not in cols_to_hide])
    else:
        st.info("В этой таблице пока нет записей.")

    pk_query = f"""
        SELECT a.attname 
        FROM pg_index i 
        JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey) 
        WHERE i.indrelid = '{chosen_entity}'::regclass AND i.indisprimary;
    """
    pk_df = run_query(pk_query)
    pk_cols = pk_df['attname'].tolist() if (pk_df is not None and not pk_df.empty) else []

    is_junction_table = len(pk_cols) > 1

    allowed_ops = ["Просмотр данных"]
    READ_ONLY_SYSTEM_VIEWS = ["Specializations", "FlightStatus", "TicketStatus"]

    if chosen_entity not in READ_ONLY_SYSTEM_VIEWS:
        if user_role == "admin":
            allowed_ops += ["Добавить запись"]
            if not is_junction_table:
                allowed_ops += ["Редактировать"]
            allowed_ops += ["Удалить запись"]
        elif user_role == "manager" and chosen_entity not in MANAGER_RESTRICTED:
            allowed_ops += ["Добавить запись"]
            if not is_junction_table:
                allowed_ops += ["Редактировать"]
        elif user_role == "cashier" and chosen_entity in CASHIER_TABLES:
            allowed_ops += ["Добавить запись"]
            if not is_junction_table:
                allowed_ops += ["Редактировать"]

    operation = st.radio("Выберите действие:", allowed_ops, horizontal=True)

    if is_junction_table and operation == "Редактировать":
        st.error("Редактирование таблиц с составными ключами заблокировано разработчиком.")
        st.stop()

    if not pk_cols and operation in ["Редактировать", "Удалить запись"]:
        st.error("СУБД не определила первичный ключ (PK) для этой таблицы.")
        st.stop()

    if operation == "Добавить запись":
        st.markdown(f"**Добавление новой записи в форму `{RU_ENTITY_NAMES.get(chosen_entity, chosen_entity)}`**")

        with st.container(border=True):
            form_payload = {}
            for field_name, field_type in cfg["fields"].items():
                is_nullable = field_name in NULLABLE_FIELDS
                label_suffix = " (необязательно)" if is_nullable else " *"
                human_label = labels_map.get(field_name, field_name)

                if field_type == "emp_list" and chosen_entity in ["Pilot", "Technician", "Dispatcher", "Cashier",
                                                                  "SecurityStaff", "FlightCrew", "BrigadeMember"]:
                    spec_map = {"Pilot": "Пилот", "Technician": "Техник", "Dispatcher": "Диспетчер",
                                "Cashier": "Кассир", "SecurityStaff": "Служба безопасности"}
                    spec_name = spec_map.get(chosen_entity, None)

                    q_emp = f"SELECT employee_id, employee_name FROM vw_employees WHERE specialization = '{spec_name}';" if spec_name else "SELECT employee_id, employee_name FROM vw_employees;"
                    lookup_dict = run_query(q_emp)

                    options = list(lookup_dict['employee_name'].tolist()) if lookup_dict is not None else []
                    chosen_label = st.selectbox(f"{human_label}{label_suffix}", options, key=f"ins_sel_{field_name}")
                    mapping_dict = dict(zip(lookup_dict['employee_name'], lookup_dict['employee_id'])) if lookup_dict is not None else {}
                    form_payload[field_name] = mapping_dict.get(chosen_label)

                elif field_type == "text":
                    form_payload[field_name] = st.text_input(f"{human_label}{label_suffix}", key=f"ins_txt_{field_name}")
                elif field_type == "int":
                    form_payload[field_name] = st.number_input(f"{human_label}{label_suffix}", step=1, value=0, key=f"ins_int_{field_name}")
                elif field_type == "float":
                    form_payload[field_name] = st.number_input(f"{human_label}{label_suffix}", value=0.0, key=f"ins_flt_{field_name}")
                elif field_type == "bool":
                    form_payload[field_name] = st.checkbox(f"{human_label}", value=False, key=f"ins_chk_{field_name}")
                elif field_type == "sex":
                    form_payload[field_name] = st.selectbox(f"{human_label}", ["M", "F"], key=f"ins_sex_{field_name}")
                elif field_type == "date":
                    min_d = date(1950, 1, 1) if field_name == "birth_date" else date(1980, 1, 1) if field_name == "hire_date" else date(1970, 1, 1)
                    form_payload[field_name] = st.date_input(f"{human_label}{label_suffix}", value=date.today(), min_value=min_d, max_value=date.today(), key=f"ins_date_{field_name}")
                elif field_type == "med_status":
                    form_payload[field_name] = st.selectbox(
                        f"{human_label}{label_suffix}",
                        ["Допущен", "Не допущен"],
                        key=f"ins_med_{field_name}"
                    )
                elif field_type == "aircraft_status":
                    form_payload[field_name] = st.selectbox(
                        f"{human_label}{label_suffix}",
                        ["Допущено", "Не допущено"],
                        key=f"ins_air_{field_name}"
                    )
                elif field_type == "bag_status":
                    form_payload[field_name] = st.selectbox(
                        f"{human_label}{label_suffix}",
                        ["Зарегистрирован", "На борту", "Не зарегистрирован"],
                        key=f"ins_bag_{field_name}"
                    )
                elif field_type == "datetime":
                    widget_key = f"ins_dttxt_{field_name}"
                    if widget_key not in st.session_state: st.session_state[widget_key] = ""
                    col_in, col_btn = st.columns([4, 1])
                    with col_in:
                        form_payload[field_name] = st.text_input(f"{human_label} (ГГГГ-ММ-ДД ЧЧ:ММ:СС){label_suffix}", key=widget_key)
                    with col_btn:
                        st.markdown("<div style='padding-top: 28px;'></div>", unsafe_allow_html=True)
                        st.button("Сейчас", key=f"btn_now_ins_{field_name}", on_click=set_now_callback, args=(widget_key,))
                elif field_type in DICTIONARY_MAPPING:
                    lookup_dict = DICTIONARY_MAPPING[field_type]()
                    options = list(lookup_dict.keys())
                    if is_nullable: options = ["Оставить пустым"] + options
                    chosen_label = st.selectbox(f"Выбор для поля «{human_label}»{label_suffix}", options, key=f"ins_dict_{field_name}")
                    form_payload[field_name] = None if chosen_label == "Оставить пустым" else lookup_dict[chosen_label]

            st.markdown(" ")
            if st.button("Сохранить новую запись", type="primary", key="submit_insert_btn"):
                for field_name, field_type in cfg["fields"].items():
                    if field_type == "datetime":
                        form_payload[field_name] = st.session_state.get(f"ins_dttxt_{field_name}", "").strip()

                for k, v in form_payload.items():
                    if isinstance(v, str) and v.strip() == "": form_payload[k] = None
                columns = ", ".join(form_payload.keys())
                placeholders = ", ".join(["%s"] * len(form_payload))
                sql_insert = f"INSERT INTO {chosen_entity} ({columns}) VALUES ({placeholders});"
                if execute_dml(sql_insert, list(form_payload.values())):
                    for field_name in cfg["fields"]:
                        key_to_clear = f"ins_dttxt_{field_name}"
                        if key_to_clear in st.session_state:
                            del st.session_state[key_to_clear]
                    st.success("Запись успешно добавлена!")
                    st.rerun()

    elif operation == "Редактировать":
        st.markdown(f"**Модификация существующей записи в таблице `{RU_ENTITY_NAMES.get(chosen_entity, chosen_entity)}`**")
        lookup_dict = get_lookup(chosen_entity, pk_cols)

        if not lookup_dict:
            st.info("Нет доступных строк для изменения.")
            st.stop()

        selected_label = st.selectbox("Выберите запись для редактирования:", list(lookup_dict.keys()))
        target_id = lookup_dict[selected_label]

        where_clause = f"{pk_cols[0]} = %s"
        params = (clean_val(target_id),)

        current_row_df = run_query(f"SELECT * FROM {chosen_entity} WHERE {where_clause}", params)
        if current_row_df is None or current_row_df.empty:
            st.error("Не удалось прочитать текущие данные из БД.")
            st.stop()

        current_values = current_row_df.iloc[0].to_dict()

        last_pk_key = f"last_pk_{chosen_entity}"
        is_row_changed = False
        if last_pk_key not in st.session_state or st.session_state[last_pk_key] != target_id:
            st.session_state[last_pk_key] = target_id
            is_row_changed = True

        for field_name, field_type in cfg["fields"].items():
            if field_type == "datetime" and field_name not in pk_cols:
                widget_key = f"upd_dttxt_{field_name}"
                if widget_key not in st.session_state or is_row_changed:
                    db_val = current_values.get(field_name)
                    st.session_state[widget_key] = db_val.strftime("%Y-%m-%d %H:%M:%S") if isinstance(db_val, datetime) else str(db_val) if db_val is not None else ""

        with st.container(border=True):
            form_payload = {}

            for field_name, field_type in cfg["fields"].items():
                if field_name in pk_cols:
                    continue

                db_val = current_values.get(field_name)
                is_nullable = field_name in NULLABLE_FIELDS
                label_suffix = " (необязательно)" if is_nullable else " *"
                human_label = labels_map.get(field_name, field_name)

                if field_type == "text":
                    form_payload[field_name] = st.text_input(f"{human_label}{label_suffix}", value=str(db_val) if db_val is not None else "", key=f"upd_txt_{field_name}")
                elif field_type == "int":
                    form_payload[field_name] = st.number_input(f"{human_label}{label_suffix}", step=1, value=int(db_val) if db_val is not None else 0, key=f"upd_int_{field_name}")
                elif field_type == "float":
                    form_payload[field_name] = st.number_input(f"{human_label}{label_suffix}", value=float(db_val) if db_val is not None else 0.0, key=f"upd_flt_{field_name}")
                elif field_type == "bool":
                    form_payload[field_name] = st.checkbox(f"{human_label}", value=bool(db_val) if db_val is not None else False, key=f"upd_chk_{field_name}")
                elif field_type == "sex":
                    default_idx = 0 if db_val == "M" else 1
                    form_payload[field_name] = st.selectbox(f"{human_label}", ["M", "F"], index=default_idx, key=f"upd_sex_{field_name}")
                elif field_type == "sex":
                    default_idx = 0 if db_val == "M" else 1
                    form_payload[field_name] = st.selectbox(f"{human_label}", ["M", "F"], index=default_idx,
                                                            key=f"upd_sex_{field_name}")
                elif field_type == "med_status":
                    options = ["Допущен", "Не допущен"]
                    default_idx = options.index(db_val) if db_val in options else 0
                    form_payload[field_name] = st.selectbox(
                        f"{human_label}",
                        options,
                        index=default_idx,
                        key=f"upd_med_{field_name}"
                    )
                elif field_type == "aircraft_status":
                    options = ["Допущено", "Не допущено"]
                    default_idx = options.index(db_val) if db_val in options else 0
                    form_payload[field_name] = st.selectbox(
                        f"{human_label}",
                        options,
                        index=default_idx,
                        key=f"upd_air_{field_name}"
                    )
                elif field_type == "bag_status":
                    options = ["Зарегистрирован", "На борту", "Не зарегистрирован"]
                    default_idx = options.index(db_val) if db_val in options else 0
                    form_payload[field_name] = st.selectbox(
                        f"{human_label}",
                        options,
                        index=default_idx,
                        key=f"upd_bag_{field_name}"
                    )
                elif field_type == "date":
                    min_d = date(1950, 1, 1) if field_name == "birth_date" else date(1980, 1, 1) if field_name == "hire_date" else date(1970, 1, 1)
                    default_date = db_val if isinstance(db_val, (date, datetime)) else date.today()
                    form_payload[field_name] = st.date_input(f"{human_label}", value=default_date, min_value=min_d, max_value=date.today(), key=f"upd_date_{field_name}")
                elif field_type == "datetime":
                    widget_key = f"upd_dttxt_{field_name}"
                    col_in, col_btn = st.columns([4, 1])
                    with col_in:
                        form_payload[field_name] = st.text_input(f"{human_label} (ГГГГ-ММ-ДД ЧЧ:ММ:СС){label_suffix}", key=widget_key)
                    with col_btn:
                        st.markdown("<div style='padding-top: 28px;'></div>", unsafe_allow_html=True)
                        st.button("Сейчас", key=f"btn_now_upd_{field_name}", on_click=set_now_callback, args=(widget_key,))
                elif field_type in DICTIONARY_MAPPING:
                    sub_lookup = DICTIONARY_MAPPING[field_type]()
                    sub_options = list(sub_lookup.keys())
                    inverse_lookup = {v: k for k, v in sub_lookup.items()}
                    current_label = inverse_lookup.get(db_val, None)

                    default_select_idx = 0
                    if is_nullable:
                        sub_options = ["Оставить пустым"] + sub_options
                        if current_label in sub_options: default_select_idx = sub_options.index(current_label)
                    else:
                        if current_label in sub_options: default_select_idx = sub_options.index(current_label)

                    chosen_label = st.selectbox(f"Выбор для поля «{human_label}»", sub_options, index=default_select_idx, key=f"upd_dict_{field_name}")
                    form_payload[field_name] = None if chosen_label == "Оставить пустым" else sub_lookup[chosen_label]

            st.markdown(" ")
            if st.button("Применить изменения", type="primary", key="submit_update_btn"):
                for field_name, field_type in cfg["fields"].items():
                    if field_type == "datetime" and field_name not in pk_cols:
                        form_payload[field_name] = st.session_state.get(f"upd_dttxt_{field_name}", "").strip()

                for k, v in form_payload.items():
                    if isinstance(v, str) and v.strip() == "": form_payload[k] = None

                if form_payload:
                    set_clauses = [f"{col} = %s" for col in form_payload.keys()]
                    sql_update = f"UPDATE {chosen_entity} SET {', '.join(set_clauses)} WHERE {where_clause};"
                    query_params = [clean_val(x) for x in form_payload.values()] + list(params)
                else:
                    st.info("Вы не изменили ни одного поля.")
                    st.stop()

                if execute_dml(sql_update, query_params):
                    for k in list(st.session_state.keys()):
                        if k.startswith(f"upd_dttxt_") or k == f"last_pk_{chosen_entity}":
                            del st.session_state[k]
                    st.success("Запись успешно обновлена!")
                    st.rerun()

    elif operation == "Удалить запись":
        st.markdown(f"**Удаление записи из таблицы `{RU_ENTITY_NAMES.get(chosen_entity, chosen_entity)}`**")
        lookup_dict = get_lookup(chosen_entity, pk_cols)

        if lookup_dict:
            delete_label = st.selectbox("Выберите запись для удаления:", list(lookup_dict.keys()), key="del_select")
            target_id = lookup_dict[delete_label]

            if len(pk_cols) == 1:
                where_clause = f"{pk_cols[0]} = %s"
                params = (clean_val(target_id),)
            else:
                where_clause = " AND ".join([f"{col} = %s" for col in pk_cols])
                params = tuple(clean_val(p) for p in target_id)

            st.warning(f"Вы собираетесь безвозвратно удалить строку!")
            if st.button(f"Подтвердить удаление", key="submit_delete_btn"):
                sql_delete = f"DELETE FROM {chosen_entity} WHERE {where_clause};"
                if execute_dml(sql_delete, params):
                    st.success("Запись успешно удалена!")
                    st.rerun()
        else:
            st.info("Нет доступных строк для удаления.")