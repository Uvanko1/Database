import streamlit as st

ROLES = {
    "admin": "Администратор системы",
    "manager": "Менеджер",
    "cashier": "Кассир / Оператор билетов"
}

PAGE_PERMISSIONS = {
    "main_page": ["admin", "manager", "cashier"],
    "crud_page": ["admin", "manager", "cashier"],
    "analytics_page": ["admin", "manager", "cashier"],
    "procedures_page": ["admin"]
}

def get_user_role():
    return st.session_state.get("user_role", "admin")

def set_user_role(role_key):
    if role_key in ROLES or role_key is None:
        st.session_state["user_role"] = role_key
    else:
        raise ValueError(f"Неизвестная роль: {role_key}")

def has_permission(page_key):
    current_role = get_user_role()
    if current_role == "admin":
        return True
    allowed_roles = PAGE_PERMISSIONS.get(page_key, [])
    return current_role in allowed_roles

def check_permission_gate(page_key):
    if not has_permission(page_key):
        st.error("Доступ заблокирован: у вашей учетной записи недостаточно прав для просмотра этого модуля.")
        st.stop()
        return False
    return True