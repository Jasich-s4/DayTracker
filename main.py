import json
from datetime import date
from pathlib import Path

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.checkbox import CheckBox
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data.json"
SETTINGS_FILE = BASE_DIR / "settings.json"

DEFAULT_TASKS = [
    {"id": 1, "title": "Утренняя разминка", "done": False},
    {"id": 2, "title": "Проверить задачи", "done": False},
    {"id": 3, "title": "Вечерний итог", "done": False},
]

DEFAULT_SETTINGS = {
    "auto_reset_daily": True,
    "last_date": "",
}


def load_json(path: Path, default):
    if not path.exists():
        save_json(path, default)
        return json.loads(json.dumps(default))
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return json.loads(json.dumps(default))


def save_json(path: Path, data):
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class TaskRow(BoxLayout):
    def __init__(self, task: dict, on_toggle, on_delete, **kwargs):
        super().__init__(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(52),
            spacing=dp(8),
            padding=[dp(8), dp(4)],
            **kwargs,
        )
        self.task = task
        self.on_toggle = on_toggle
        self.on_delete = on_delete

        self.checkbox = CheckBox(
            active=bool(task.get("done", False)),
            size_hint_x=None,
            width=dp(44),
        )
        self.checkbox.bind(active=self._handle_toggle)

        self.label = Label(
            text=self._format_title(),
            halign="left",
            valign="middle",
            text_size=(None, None),
            color=(0.55, 0.55, 0.55, 1) if task.get("done") else (1, 1, 1, 1),
        )
        self.label.bind(size=self._update_text_size)

        del_btn = Button(
            text="×",
            size_hint_x=None,
            width=dp(40),
        )
        del_btn.bind(on_release=lambda *_: self.on_delete(self.task))

        self.add_widget(self.checkbox)
        self.add_widget(self.label)
        self.add_widget(del_btn)

    def _format_title(self) -> str:
        title = str(self.task.get("title", ""))
        return f"[s]{title}[/s]" if self.task.get("done") else title

    def _update_text_size(self, instance, value):
        instance.text_size = (value[0], None)
        instance.markup = True

    def _handle_toggle(self, _checkbox, value: bool):
        self.task["done"] = bool(value)
        self.label.text = self._format_title()
        self.label.color = (0.55, 0.55, 0.55, 1) if value else (1, 1, 1, 1)
        self.on_toggle(self.task)


class DayTrackerApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.settings = DEFAULT_SETTINGS.copy()
        self.tasks = []
        self.list_layout = None
        self.input_field = None
        self.progress_label = None

    def build(self):
        Window.clearcolor = (0.10, 0.11, 0.13, 1)

        self.settings = load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
        raw_tasks = load_json(DATA_FILE, DEFAULT_TASKS)
        self.tasks = raw_tasks if isinstance(raw_tasks, list) else list(DEFAULT_TASKS)

        self._check_daily_reset()

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))

        header = BoxLayout(size_hint_y=None, height=dp(40))
        title_lbl = Label(
            text="DayTracker",
            font_size=dp(22),
            bold=True,
            halign="left",
            valign="middle",
        )
        title_lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))

        self.progress_label = Label(
            text="",
            size_hint_x=None,
            width=dp(90),
            halign="right",
            valign="middle",
        )
        self.progress_label.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))

        header.add_widget(title_lbl)
        header.add_widget(self.progress_label)
        root.add_widget(header)

        add_bar = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        self.input_field = TextInput(
            hint_text="Новая задача на день...",
            multiline=False,
        )
        self.input_field.bind(on_text_validate=lambda *_: self.add_task())

        add_btn = Button(text="+", size_hint_x=None, width=dp(56), font_size=dp(22))
        add_btn.bind(on_release=lambda *_: self.add_task())

        add_bar.add_widget(self.input_field)
        add_bar.add_widget(add_btn)
        root.add_widget(add_bar)

        scroll = ScrollView(do_scroll_x=False)
        self.list_layout = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(6),
        )
        self.list_layout.bind(minimum_height=self.list_layout.setter("height"))
        scroll.add_widget(self.list_layout)
        root.add_widget(scroll)

        footer = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        reset_btn = Button(text="Сбросить галочки")
        reset_btn.bind(on_release=lambda *_: self.reset_checks())
        footer.add_widget(reset_btn)
        root.add_widget(footer)

        self.refresh_list()
        return root

    def _check_daily_reset(self):
        today_str = date.today().isoformat()
        auto_reset = bool(self.settings.get("auto_reset_daily", True))
        last_date = self.settings.get("last_date", "")

        if auto_reset and last_date and last_date != today_str:
            for item in self.tasks:
                item["done"] = False
            save_json(DATA_FILE, self.tasks)

        if last_date != today_str:
            self.settings["last_date"] = today_str
            save_json(SETTINGS_FILE, self.settings)

    def _next_id(self) -> int:
        ids = [int(t.get("id", 0)) for t in self.tasks if str(t.get("id", "")).isdigit()]
        return (max(ids) + 1) if ids else 1

    def add_task(self):
        text = (self.input_field.text or "").strip()
        if not text:
            return
        self.tasks.append({"id": self._next_id(), "title": text, "done": False})
        self.input_field.text = ""
        save_json(DATA_FILE, self.tasks)
        self.refresh_list()

    def on_task_toggle(self, _task: dict):
        save_json(DATA_FILE, self.tasks)
        self._update_progress()

    def delete_task(self, task: dict):
        self.tasks = [t for t in self.tasks if t is not task]
        save_json(DATA_FILE, self.tasks)
        self.refresh_list()

    def reset_checks(self):
        for item in self.tasks:
            item["done"] = False
        save_json(DATA_FILE, self.tasks)
        self.refresh_list()

    def _update_progress(self):
        total = len(self.tasks)
        done = sum(1 for t in self.tasks if t.get("done"))
        self.progress_label.text = f"{done}/{total}"

    def refresh_list(self):
        self.list_layout.clear_widgets()
        for task in self.tasks:
            row = TaskRow(
                task=task,
                on_toggle=self.on_task_toggle,
                on_delete=self.delete_task,
            )
            self.list_layout.add_widget(row)
        self._update_progress()


if __name__ == "__main__":
    DayTrackerApp().run()
