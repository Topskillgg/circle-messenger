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


    
    
    def load_rooms(e):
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
        result = requests.get(f"{API_URL}/rooms/{current_room_id}/messages", headers=headers)
        text_messages.controls.clear()
        data = result.json()
        for msg in data:
            text_messages.controls.append(ft.Text(f"{msg['user_id']}: {msg['text']}"))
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

    login_view = ft.Column(
        controls=[txt_username, txt_password, ft.FilledButton("Войти", on_click=login)]
    )
    text_messages = ft.ListView(controls=[], spacing=10, height=100)

    chat_view = ft.Column(
        controls=[
            ft.Text("Добро пожаловать в чат!"),
            ft.TextField(hint_text="Введите сообщение"),
            ft.Button("Отправить сообщение", on_click=add_message),
            ft.Button("Вернуться к чатам", on_click=load_rooms),
            text_messages
            
        ]
    )
    user_message = chat_view.controls[1]
    chat_view.visible = False

    rooms_list = ft.ListView(controls=[], spacing=10, height=150)

    rooms_view = ft.Column(controls=[ft.Text("Выберите комнату:"), rooms_list])
    rooms_view.visible = False
    page.add(login_view, chat_view, rooms_view)
    page.update()


def main(page: ft.Page):
    page.title = "Мессенджер 'Круг'"
    login_page(page)


ft.run(main)
