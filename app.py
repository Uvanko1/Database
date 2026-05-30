import streamlit as st
import permissions as perm
from modules.crud_page import show_crud_page
from modules.analytics_page import show_analytics_page
from modules.procedures_page import show_procedures_page

USERS_CREDENTIALS = {
    "admin": {"password": "admin123", "role": "admin"},
    "manager": {"password": "manager123", "role": "manager"},
    "cashier": {"password": "cashier123", "role": "cashier"}
}


def main():
    st.set_page_config(page_title="Аэропорт", layout="wide")

    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
    if "user_role" not in st.session_state:
        st.session_state["user_role"] = "admin"
    if not st.session_state["authenticated"]:
        st.sidebar.title("Аэропорт")
        st.sidebar.info("Пожалуйста, авторизуйтесь для доступа к системе.")

        st.markdown("<h2 style='text-align: center;'>Вход в систему Аэропорта</h2>", unsafe_allow_html=True)
        with st.container(border=True):
            username = st.text_input("Логин", placeholder="Введите логин (admin, manager, cashier)")
            password = st.text_input("Пароль", type="password", placeholder="Введите пароль")

            st.markdown(" ")
            if st.button("Войти в систему", type="primary", use_container_width=True):
                if username in USERS_CREDENTIALS and USERS_CREDENTIALS[username]["password"] == password:
                    st.session_state["authenticated"] = True
                    st.session_state["username"] = username
                    st.session_state["user_role"] = USERS_CREDENTIALS[username]["role"]
                    st.success("Успешный вход!")
                    st.rerun()
                else:
                    st.error("Неверный логин или пароль. Попробуйте еще раз.")
        st.stop()

    st.sidebar.title("Авторизация")
    current_username = st.session_state.get("username")
    st.sidebar.markdown(f"Вы зашли как: **{current_username}**")

    available_role_keys = list(perm.ROLES.keys())

    if current_username == "admin":
        current_role = st.session_state["user_role"]

        if current_role in available_role_keys:
            default_index = available_role_keys.index(current_role)
        else:
            default_index = 0

        selected_role_label = st.sidebar.selectbox(
            "Текущий пользователь (тест прав):",
            options=[perm.ROLES[k] for k in available_role_keys],
            index=default_index
        )

        role_key = [k for k, v in perm.ROLES.items() if v == selected_role_label][0]
        st.session_state["user_role"] = role_key
        perm.set_user_role(role_key)

    else:
        role_key = USERS_CREDENTIALS[current_username]["role"]
        st.session_state["user_role"] = role_key
        perm.set_user_role(role_key)

    st.sidebar.markdown(f"**Ваш technical level:** `{st.session_state['user_role'].upper()}`")
    st.sidebar.write("---")

    st.sidebar.title("Навигация")
    menu_options = []

    if perm.has_permission("crud_page"):
        menu_options.append("Управление данными (CRUD)")
    if perm.has_permission("analytics_page"):
        menu_options.append("Бизнес-аналитика (13 запросов)")
    if perm.has_permission("procedures_page"):
        menu_options.append("Системные процедуры")


    choice_idx = 0

    choice = st.sidebar.radio("Перейти к модулю:", menu_options, index=choice_idx)
    st.session_state["previous_choice"] = choice

    st.sidebar.write("---")
    if st.sidebar.button("Выйти из системы", type="secondary", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

    if choice == "Управление данными (CRUD)":
        if perm.check_permission_gate("crud_page"):
            show_crud_page()

    elif choice == "Бизнес-аналитика (13 запросов)":
        if perm.check_permission_gate("analytics_page"):
            show_analytics_page()

    elif choice == "Системные процедуры":
        if perm.check_permission_gate("procedures_page"):
            show_procedures_page()


if __name__ == "__main__":
    main()