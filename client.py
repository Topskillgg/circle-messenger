import flet as ft
import requests

API_URL = "http://127.0.0.1:8000"


def login_page(page: ft.Page):
    txt_username = ft.TextField(hint_text="Логин")
    txt_password = ft.TextField(hint_text="Пароль", password=True)
    access_token = ""
    headers = {}
    current_room_id = None

    def login(e):
        nonlocal access_token
        nonlocal headers
        try:
            result = requests.post(
                f"{API_URL}/login",
                data={"username": txt_username.value, "password": txt_password.value},
            )
            if result.status_code == 422:
                print("422:", result.json())
            elif result.status_code == 200:
                access_token = result.json()["access_token"]
                headers = {"Authorization": f"Bearer {access_token}"}
                load_rooms(e)
                page.update()
            else:
                print(result.json())
        except Exception as es:
            print(es)

    def load_rooms(e=None):
        rooms_view.visible = True
        login_view.visible = False
        chat_view.visible = False
        result = requests.get(f"{API_URL}/rooms", headers=headers)
        rooms_list.controls.clear()
        data = result.json()
        for room in data:
            rooms_list.controls.append(
                ft.Button(content=room["title"], on_click=open_room, data=room["id"])
            )

        page.update()

    def open_room(e):
        nonlocal current_room_id
        current_room_id = e.control.data
        rooms_view.visible = False
        chat_view.visible = True
        load_messages(current_room_id)

    def load_messages(e=None):
        result = requests.get(
            f"{API_URL}/rooms/{current_room_id}/messages", headers=headers
        )
        text_messages.controls.clear()
        data = result.json()
        for msg in data:
            text_messages.controls.append(ft.Row(controls=[ft.Text(f"{msg['username']}: {msg['text']}"), ft.IconButton(icon=ft.Icons.DELETE, on_click=delete_message, data=msg['id'])] ))
        page.update()

    def add_message(e=None):
        if user_message.value != "":
            result = requests.post(
                f"{API_URL}/rooms/{current_room_id}/messages",
                headers=headers,
                json={"text": user_message.value},
            )
        user_message.value = ""
        load_messages()

    def add_room(e=None):
        if room_title.value != "":
            result = requests.post(
                f"{API_URL}/rooms", headers=headers, json={"title": room_title.value}
            )
        room_title.value = ""
        load_rooms()

    def use_invite_code(e=None):
        if room_invite_code.value !='':
            result = requests.post(
                f"{API_URL}/rooms/join", headers=headers, json={'invite_code': room_invite_code.value}
            )
        room_invite_code.value = ''
        load_rooms()

    def delete_message(e):
        msg_id = e.control.data
        result = requests.delete(f'{API_URL}/rooms/{current_room_id}/messages/{msg_id}', headers=headers)
        load_messages()
        

    login_view = ft.Column(
        controls=[txt_username, txt_password, ft.FilledButton("Войти", on_click=login)]
    )

    chat_view = ft.Column(
        controls=[
            ft.Text("Добро пожаловать в чат!"),
            ft.TextField(hint_text="Введите сообщение"),
            ft.Button("Отправить сообщение", on_click=add_message),
            ft.Button("Вернуться к чатам", on_click=load_rooms),
            ft.ListView(controls=[], spacing=10, height=100)
        ]
    )
    text_messages = chat_view.controls[4]
    user_message = chat_view.controls[1]
    chat_view.visible = False

    rooms_list = ft.ListView(controls=[], spacing=10, height=150)

    rooms_view = ft.Column(
        controls=[
            ft.Text("Выберите комнату:"),
            rooms_list,
            ft.TextField(hint_text="Название комнаты"),
            ft.Button("Создать комнату", on_click=add_room),
            ft.TextField(hint_text="Код приглашения"),
            ft.Button("Использовать", on_click=use_invite_code),
        ]
    )
    room_invite_code = rooms_view.controls[4]
    room_title = rooms_view.controls[2]
    rooms_view.visible = False
    page.add(login_view, chat_view, rooms_view)
    page.update()


def main(page: ft.Page):
    page.title = "Мессенджер 'Круг'"
    login_page(page)


ft.run(main)
