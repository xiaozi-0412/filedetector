from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.recycleview import RecycleView
from kivy.uix.recycleview.views import RecycleDataViewBehavior
from kivy.uix.recycleboxlayout import RecycleBoxLayout
from kivy.uix.behaviors import FocusBehavior
from kivy.uix.recycleview.layout import LayoutSelectionBehavior
from kivy.core.text import LabelBase
import os, json

# 解决中文方框！注册中文字体（Windows系统）
LabelBase.register(name="SimHei", fn_regular="C:/Windows/Fonts/simhei.ttf")

# 安卓权限
try:
    from android.permissions import request_permissions, Permission
    ANDROID = True
except Exception:
    ANDROID = False

SAVE_NAME = "record.json"

def load_records():
    if os.path.exists(SAVE_NAME):
        try:
            with open(SAVE_NAME, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
    return []

def save_records(data):
    with open(SAVE_NAME, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# 列表选中相关
class SelectableRecycleBoxLayout(FocusBehavior, LayoutSelectionBehavior, RecycleBoxLayout):
    pass

class SelectableLabel(RecycleDataViewBehavior, Label):
    index = None
    selected = False
    selectable = True

    def refresh_view_attrs(self, rv, index, data):
        self.index = index
        self.text = data['text']
        self.font_name = "SimHei"
        return super().refresh_view_attrs(rv, index, data)

    def on_touch_down(self, touch):
        if super().on_touch_down(touch):
            return True
        if self.collide_point(*touch.pos) and self.selectable:
            return self.parent.select_with_touch(self.index, touch)

class MainLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.spacing = 8
        self.padding = 10

        self.records = load_records()

        # 标题
        title_label = Label(text="文件检测器", font_name="SimHei", font_size=22, size_hint_y=0.1)
        self.add_widget(title_label)

        # 路径输入框
        self.path_input = TextInput(hint_text="粘贴路径", font_name="SimHei", size_hint_y=0.12)
        self.add_widget(self.path_input)

        # 按钮行1
        btn_row = BoxLayout(spacing=6, size_hint_y=0.12)
        btn_add_file = Button(text="添加文件", font_name="SimHei", background_color=(0.18,0.44,0.31,1))
        btn_add_file.bind(on_press=self.select_file)
        btn_add_folder = Button(text="添加文件夹", font_name="SimHei", background_color=(0.18,0.44,0.31,1))
        btn_add_folder.bind(on_press=self.select_folder)
        btn_check = Button(text="检测选中", font_name="SimHei", background_color=(0.17,0.36,0.58,1))
        btn_check.bind(on_press=self.check_selected)
        btn_row.add_widget(btn_add_file)
        btn_row.add_widget(btn_add_folder)
        btn_row.add_widget(btn_check)
        self.add_widget(btn_row)

        # 新版列表 RecycleView
        self.rv = RecycleView(size_hint_y=0.6)
        layout = SelectableRecycleBoxLayout(
            default_size=(None, 40),
            default_size_hint=(1, None),
            size_hint_y=None,
            height=self.minimum_height,
            orientation='vertical'
        )
        self.rv.add_widget(layout)
        self.rv.layout_manager = layout
        self.add_widget(self.rv)

        # 按钮行2
        btn_row2 = BoxLayout(spacing=6, size_hint_y=0.12)
        btn_del = Button(text="删除本条", font_name="SimHei", background_color=(0.6,0.29,0.23,1))
        btn_del.bind(on_press=self.del_selected)
        btn_clear = Button(text="清空全部", font_name="SimHei", background_color=(0.6,0.29,0.23,1))
        btn_clear.bind(on_press=self.clear_all)
        btn_row2.add_widget(btn_del)
        btn_row2.add_widget(btn_clear)
        self.add_widget(btn_row2)

        self.refresh_list()

    def refresh_list(self):
        self.rv.data = [{'text': item} for item in self.records]

    def select_file(self, inst):
        popup = Popup(title="选择文件", size_hint=(0.9,0.9))
        popup.title_label.font_name = "SimHei"
        fc = FileChooserListView()
        fc.bind(on_submit=lambda x,path: self.add_path(path, popup))
        popup.content = fc
        popup.open()

    def select_folder(self, inst):
        popup = Popup(title="选择文件夹", size_hint=(0.9,0.9))
        popup.title_label.font_name = "SimHei"
        fc = FileChooserListView()
        fc.dirselect = True
        fc.bind(on_submit=lambda x,path: self.add_path(path, popup))
        popup.content = fc
        popup.open()

    def add_path(self, path, popup):
        if path and path not in self.records:
            self.records.append(path)
            save_records(self.records)
            self.refresh_list()
        popup.dismiss()

    def check_selected(self, inst):
        sel = self.rv.layout_manager.selected_nodes
        if not sel:
            pop = Popup(title="提示", content=Label(text="请先选中一条记录", font_name="SimHei"), size_hint=(0.7,0.3))
            pop.title_label.font_name = "SimHei"
            pop.open()
            return
        idx = sel[0]
        p = self.records[idx]
        if os.path.exists(p):
            msg = f"✅ 存在\n{p}"
        else:
            msg = f"❌ 不存在\n{p}"
        pop = Popup(title="检测结果", content=Label(text=msg, font_name="SimHei"), size_hint=(0.8,0.5))
        pop.title_label.font_name = "SimHei"
        pop.open()

    def del_selected(self, inst):
        sel = self.rv.layout_manager.selected_nodes
        if not sel:
            pop = Popup(title="提示", content=Label(text="请先选中一条记录！", font_name="SimHei"), size_hint=(0.7,0.3))
            pop.title_label.font_name = "SimHei"
            pop.open()
            return
        idx = sel[0]
        del self.records[idx]
        save_records(self.records)
        self.refresh_list()

    def clear_all(self, inst):
        self.records.clear()
        save_records(self.records)
        self.refresh_list()

class AndroidFileCheckApp(App):
    def build(self):
        self.title = "文件检测器"
        if ANDROID:
            request_permissions([Permission.READ_EXTERNAL_STORAGE, Permission.WRITE_EXTERNAL_STORAGE])
        return MainLayout()

if __name__ == "__main__":
    AndroidFileCheckApp().run()
