from db_service import run_query


def get_preparation_type_dict():
    df = run_query("SELECT DISTINCT preparation_type FROM FlightPreparation WHERE preparation_type IS NOT NULL;")
    if df is None or df.empty:
        return {
            "Технический осмотр": "Технический осмотр",
            "Заправка топливом": "Заправка топливом",
            "Уборка салона": "Уборка салона",
            "Загрузка бортового питания": "Загрузка бортового питания",
            "Проверка систем связи": "Проверка систем связи"
        }

    return {str(row['preparation_type']): str(row['preparation_type']) for _, row in df.iterrows()}

def get_airport_dict():
    sql = "SELECT airport_id, label FROM vw_airport_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['airport_id'] for _, row in df.iterrows()}
    return {}

def get_employee_dict():
    sql = "SELECT employee_id, label FROM vw_employee_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['employee_id'] for _, row in df.iterrows()}
    return {}

def get_passenger_dict():
    sql = "SELECT passenger_id, label FROM vw_passenger_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['passenger_id'] for _, row in df.iterrows()}
    return {}

def get_department_dict():
    sql = "SELECT department_id, label FROM vw_department_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['department_id'] for _, row in df.iterrows()}
    return {}

def get_specialization_dict():
    sql = "SELECT specialization_id, label FROM vw_specialization_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['specialization_id'] for _, row in df.iterrows()}
    return {}

def get_brigade_dict():
    sql = "SELECT brigade_id, label FROM vw_brigade_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['brigade_id'] for _, row in df.iterrows()}
    return {}

def get_aircraft_type_dict():
    sql = "SELECT type_id, label FROM vw_aircraft_type_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['type_id'] for _, row in df.iterrows()}
    return {}

def get_aircraft_dict():
    sql = "SELECT aircraft_id, label FROM vw_aircraft_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['aircraft_id'] for _, row in df.iterrows()}
    return {}

def get_flight_category_dict():
    sql = "SELECT category_id, label FROM vw_flight_category_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['category_id'] for _, row in df.iterrows()}
    return {}

def get_flight_status_dict():
    sql = "SELECT status_id, label FROM vw_flight_status_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['status_id'] for _, row in df.iterrows()}
    return {}

def get_ticket_status_dict():
    sql = "SELECT status_id, label FROM vw_ticket_status_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['status_id'] for _, row in df.iterrows()}
    return {}

def get_agency_dict():
    sql = "SELECT agency_id, label FROM vw_agency_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['agency_id'] for _, row in df.iterrows()}
    return {}

def get_flight_dict():
    sql = "SELECT flight_id, label FROM vw_flight_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['flight_id'] for _, row in df.iterrows()}
    return {}

def get_instance_dict():
    sql = "SELECT instance_id, label FROM vw_instance_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['instance_id'] for _, row in df.iterrows()}
    return {}

def get_ticket_dict():
    sql = "SELECT ticket_id, label FROM vw_ticket_selector;"
    df = run_query(sql)
    if df is not None and not df.empty:
        return {str(row['label']).strip(): row['ticket_id'] for _, row in df.iterrows()}
    return {}