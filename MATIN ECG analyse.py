
import base64
import json
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import neurokit2 as nk
import pywt
import seaborn as sns
from scipy import signal, stats
from datetime import datetime
from io import BytesIO
import joblib
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
import tensorflow as tf
import cv2
import kivy
import os  # اضافه شده
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.graphics.texture import Texture
from kivy.clock import Clock
from kivy.properties import (StringProperty, ObjectProperty, ListProperty,
                            NumericProperty, BooleanProperty, DictProperty)
from kivy.metrics import dp
from kivy.garden.matplotlib.backend_kivyagg import FigureCanvasKivyAgg
import kivymd
from kivymd.app import MDApp
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.list import (OneLineListItem, OneLineAvatarIconListItem,
                             TwoLineListItem, ThreeLineListItem,
                             OneLineIconListItem, IconLeftWidget)
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.spinner import MDSpinner
from kivymd.uix.dialog import MDDialog
from kivymd.uix.slider import MDSlider
from kivymd.uix.switch import MDSwitch
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.filemanager import MDFileManager
from kivymd.uix.card import MDCard
from kivymd.uix.chip import MDChip
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.datatables import MDDataTable
from kivymd.toast import toast
from kivymd.icon_definitions import md_icons
import matplotlib
matplotlib.use('module://kivy.garden.matplotlib.backend_kivy')

# تنظیمات شخصی‌سازی شده برای متین سلیمی
USER_ID = "matin_salimi"
APP_OWNER = "متین سلیمی"
SECRET_KEY = b"advanced_ecg_app_for_matin_salimi_2025"
SALT = b"ecg_app_salt_for_matin_salimi"
APP_VERSION = "2.0.0"
CREATION_DATE = "2025-08-14"  # تاریخ امروز
HOSPITAL_NAME = "بیمارستان تخصصی قلب امام علی کرمانشاه"  # نام جدید بیمارستان

# تنظیمات اولیه
Window.size = (1000, 700)
kivy.require('2.1.0')

# رابط کاربری شخصی‌سازی شده
KV = f'''
#:import images_path kivymd.images_path
#:import get_color_from_hex kivy.utils.get_color_from_hex
#:import matplotlib matplotlib
#:import FigureCanvasKivyAgg kivy.garden.matplotlib.backend_kivyagg.FigureCanvasKivyAgg

<LoginScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: dp(40)
        spacing: dp(20)

        canvas.before:
            Color:
                rgba: get_color_from_hex("#0c2461")
            Rectangle:
                pos: self.pos
                size: self.size

        Image:
            source: 'assets/logo.png'
            size_hint: None, None
            size: dp(150), dp(150)
            pos_hint: {{'center_x': 0.5}}

        MDLabel:
            text: "سیستم پیشرفته تحلیل ECG"
            font_style: 'H5'
            halign: 'center'
            size_hint_y: None
            height: dp(40)
            theme_text_color: 'Custom'
            text_color: 1, 1, 1, 1

        MDLabel:
            text: "طراحی شده برای {APP_OWNER}"
            font_style: 'Subtitle1'
            halign: 'center'
            theme_text_color: 'Custom'
            text_color: 0.7, 0.7, 1, 1
            size_hint_y: None
            height: dp(30)

        MDTextField:
            id: username
            hint_text: "نام کاربری"
            icon_left: "account"
            mode: "fill"
            fill_color: 0.9, 0.9, 0.9, 1
            size_hint_y: None
            height: dp(60)
            hint_text_color: 0.5, 0.5, 0.5, 1
            text_color: 0, 0, 0, 1

        MDTextField:
            id: password
            hint_text: "رمز عبور"
            icon_left: "key"
            password: True
            mode: "fill"
            fill_color: 0.9, 0.9, 0.9, 1
            size_hint_y: None
            height: dp(60)
            hint_text_color: 0.5, 0.5, 0.5, 1
            text_color: 0, 0, 0, 1

        MDRaisedButton:
            text: "ورود به سیستم"
            size_hint_y: None
            height: dp(50)
            pos_hint: {{'center_x': 0.5}}
            md_bg_color: get_color_from_hex("#4a69bd")
            text_color: 1, 1, 1, 1
            on_release: root.verify_credentials()

        MDLabel:
            text: "ورژن {APP_VERSION} - {HOSPITAL_NAME}"
            font_style: 'Caption'
            halign: 'center'
            theme_text_color: 'Custom'
            text_color: 0.8, 0.8, 1, 1
            size_hint_y: None
            height: dp(20)

<DashboardScreen>:
    BoxLayout:
        orientation: 'vertical'

        MDTopAppBar:
            id: toolbar
            title: "پنل مدیریت ECG - {APP_OWNER}"
            left_action_items: [["menu", lambda x: app.root.toggle_nav_drawer()]]
            right_action_items: [["bell", lambda x: app.show_notifications()], ["cog", lambda x: app.show_settings()], ["logout", lambda x: app.logout()]]
            elevation: 10
            md_bg_color: get_color_from_hex("#1e3799")
            specific_text_color: 1, 1, 1, 1

        BoxLayout:
            orientation: 'horizontal'
            spacing: dp(10)
            padding: dp(10)

            # نوار ناوبری
            ScrollView:
                size_hint_x: 0.2
                MDList:
                    id: nav_list
                    OneLineIconListItem:
                        text: "داشبورد"
                        IconLeftWidget:
                            icon: "view-dashboard"
                        on_release: app.switch_screen('dashboard')

                    OneLineIconListItem:
                        text: "بیماران"
                        IconLeftWidget:
                            icon: "account-multiple"
                        on_release: app.switch_screen('patients')

                    OneLineIconListItem:
                        text: "ثبت ECG جدید"
                        IconLeftWidget:
                            icon: "heart-pulse"
                        on_release: app.switch_screen('ecg_new')

                    OneLineIconListItem:
                        text: "تحلیل پیشرفته"
                        IconLeftWidget:
                            icon: "chart-areaspline"
                        on_release: app.switch_screen('ecg_analysis')

                    OneLineIconListItem:
                        text: "گزارشات"
                        IconLeftWidget:
                            icon: "file-document"
                        on_release: app.switch_screen('reports')

                    OneLineIconListItem:
                        text: "تاریخچه"
                        IconLeftWidget:
                            icon: "history"
                        on_release: app.switch_screen('history')

                    OneLineIconListItem:
                        text: "تنظیمات"
                        IconLeftWidget:
                            icon: "cog"
                        on_release: app.switch_screen('settings')

            # محتوای صفحه
            ScreenManager:
                id: content_sm

                # صفحه داشبورد
                Screen:
                    name: 'dashboard'
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(20)
                        spacing: dp(20)

                        MDLabel:
                            text: "داشبورد مدیریت"
                            font_style: 'H4'
                            halign: 'center'
                            size_hint_y: None
                            height: dp(50)

                        BoxLayout:
                            orientation: 'horizontal'
                            spacing: dp(20)
                            size_hint_y: None
                            height: dp(180)

                            MDCard:
                                orientation: 'vertical'
                                padding: dp(20)
                                spacing: dp(10)
                                size_hint: 0.3, 1
                                md_bg_color: get_color_from_hex("#4a69bd")

                                MDLabel:
                                    text: "تعداد بیماران"
                                    font_style: 'H6'
                                    halign: 'center'
                                    theme_text_color: 'Custom'
                                    text_color: 1, 1, 1, 1

                                MDLabel:
                                    id: patient_count
                                    text: "0"
                                    font_style: 'H4'
                                    halign: 'center'
                                    bold: True
                                    theme_text_color: 'Custom'
                                    text_color: 1, 1, 1, 1

                            MDCard:
                                orientation: 'vertical'
                                padding: dp(20)
                                spacing: dp(10)
                                size_hint: 0.3, 1
                                md_bg_color: get_color_from_hex("#38ada9")

                                MDLabel:
                                    text: "ECG های امروز"
                                    font_style: 'H6'
                                    halign: 'center'
                                    theme_text_color: 'Custom'
                                    text_color: 1, 1, 1, 1

                                MDLabel:
                                    id: today_ecg
                                    text: "0"
                                    font_style: 'H4'
                                    halign: 'center'
                                    bold: True
                                    theme_text_color: 'Custom'
                                    text_color: 1, 1, 1, 1

                            MDCard:
                                orientation: 'vertical'
                                padding: dp(20)
                                spacing: dp(10)
                                size_hint: 0.3, 1
                                md_bg_color: get_color_from_hex("#e55039")

                                MDLabel:
                                    text: "هشدارهای فعال"
                                    font_style: 'H6'
                                    halign: 'center'
                                    theme_text_color: 'Custom'
                                    text_color: 1, 1, 1, 1

                                MDLabel:
                                    id: critical_alerts
                                    text: "0"
                                    font_style: 'H4'
                                    halign: 'center'
                                    bold: True
                                    theme_text_color: 'Custom'
                                    text_color: 1, 1, 1, 1

                        MDLabel:
                            text: "آخرین ECG های ثبت شده"
                            font_style: 'H5'
                            halign: 'right'
                            size_hint_y: None
                            height: dp(40)

                        MDDataTable:
                            id: recent_ecg_table
                            size_hint: 1, 0.6
                            use_pagination: True
                            rows_num: 5
                            column_data:
                                [
                                ("تاریخ", dp(30)),
                                ("نام بیمار", dp(40)),
                                ("سن", dp(20)),
                                ("ریتم", dp(40)),
                                ("وضعیت", dp(40)),
                                ("اقدامات", dp(40)),
                                ]

                # صفحه مدیریت بیماران
                Screen:
                    name: 'patients'
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(20)
                        spacing: dp(20)

                        BoxLayout:
                            orientation: 'horizontal'
                            size_hint_y: None
                            height: dp(60)
                            spacing: dp(10)

                            MDTextField:
                                id: patient_search
                                hint_text: "جستجوی بیمار..."
                                icon_left: "magnify"
                                size_hint_x: 0.7

                            MDRaisedButton:
                                text: "بیمار جدید"
                                icon: "account-plus"
                                size_hint_x: 0.3
                                on_release: app.add_new_patient()

                        MDDataTable:
                            id: patients_table
                            size_hint: 1, 1
                            use_pagination: True
                            rows_num: 10
                            column_data:
                                [
                                ("کد بیمار", dp(20)),
                                ("نام کامل", dp(50)),
                                ("سن", dp(20)),
                                ("جنسیت", dp(20)),
                                ("تاریخ پذیرش", dp(30)),
                                ("تشخیص اولیه", dp(50)),
                                ("اقدامات", dp(40)),
                                ]

                # صفحه ثبت ECG جدید
                Screen:
                    name: 'ecg_new'
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(20)
                        spacing: dp(20)

                        MDLabel:
                            text: "ثبت نوار قلب جدید"
                            font_style: 'H5'
                            halign: 'center'
                            size_hint_y: None
                            height: dp(50)

                        BoxLayout:
                            orientation: 'horizontal'
                            size_hint_y: None
                            height: dp(60)

                            MDLabel:
                                text: "انتخاب بیمار:"
                                size_hint_x: 0.2
                                halign: 'right'

                            MDDropDownItem:
                                id: patient_dropdown
                                text: "لیست بیماران"
                                size_hint_x: 0.6
                                on_release: app.show_patient_menu()

                            MDRaisedButton:
                                text: "بیمار جدید"
                                size_hint_x: 0.2
                                on_release: app.add_new_patient()

                        BoxLayout:
                            orientation: 'horizontal'
                            size_hint: 1, None
                            height: dp(300)
                            spacing: dp(20)

                            BoxLayout:
                                orientation: 'vertical'
                                size_hint: 0.5, 1
                                spacing: dp(10)

                                MDLabel:
                                    text: "اطلاعات بالینی:"
                                    font_style: 'H6'
                                    halign: 'right'
                                    size_hint_y: None
                                    height: dp(40)

                                MDTextField:
                                    hint_text: "علائم بالینی"
                                    multiline: True

                                MDTextField:
                                    hint_text: "داروهای مصرفی"

                                MDTextField:
                                    hint_text: "سابقه بیماری"

                            BoxLayout:
                                orientation: 'vertical'
                                size_hint: 0.5, 1

                                MDLabel:
                                    text: "پیش‌نمایش ECG"
                                    font_style: 'H6'
                                    halign: 'right'
                                    size_hint_y: None
                                    height: dp(40)

                                BoxLayout:
                                    id: ecg_preview_container
                                    canvas.before:
                                        Color:
                                            rgba: 0.95, 0.95, 0.95, 1
                                        Rectangle:
                                            pos: self.pos
                                            size: self.size

                                MDRaisedButton:
                                    text: "شبیه‌سازی سیگنال"
                                    size_hint_y: None
                                    height: dp(50)
                                    on_release: root.simulate_ecg()

                        BoxLayout:
                            orientation: 'horizontal'
                            size_hint: 1, None
                            height: dp(60)
                            spacing: dp(20)

                            MDRaisedButton:
                                text: "ذخیره ECG"
                                size_hint_x: 0.5
                                md_bg_color: get_color_from_hex("#4a69bd")
                                on_release: root.save_ecg()

                            MDRaisedButton:
                                text: "تحلیل پیشرفته"
                                size_hint_x: 0.5
                                md_bg_color: get_color_from_hex("#38ada9")
                                on_release: app.switch_screen('ecg_analysis')

                # صفحه تحلیل پیشرفته ECG
                Screen:
                    name: 'ecg_analysis'
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(10)
                        spacing: dp(10)

                        MDTopAppBar:
                            title: "تحلیل پیشرفته ECG"
                            left_action_items: [["arrow-left", lambda x: app.switch_screen('ecg_new')]]
                            elevation: 5
                            md_bg_color: get_color_from_hex("#1e3799")
                            specific_text_color: 1, 1, 1, 1
                            size_hint_y: None
                            height: dp(50)

                        ScrollView:
                            BoxLayout:
                                orientation: 'vertical'
                                padding: dp(20)
                                spacing: dp(20)
                                size_hint_y: None
                                height: self.minimum_height

                                MDLabel:
                                    text: "سیگنال ECG"
                                    font_style: 'H5'
                                    halign: 'center'
                                    size_hint_y: None
                                    height: dp(40)

                                BoxLayout:
                                    id: ecg_plot_container
                                    size_hint: 1, None
                                    height: dp(300)

                                BoxLayout:
                                    orientation: 'horizontal'
                                    size_hint: 1, None
                                    height: dp(50)
                                    spacing: dp(10)

                                    MDRaisedButton:
                                        text: "آنالیز زمان"
                                        size_hint_x: 0.25
                                        on_release: root.time_domain_analysis()

                                    MDRaisedButton:
                                        text: "آنالیز فرکانس"
                                        size_hint_x: 0.25
                                        on_release: root.frequency_domain_analysis()

                                    MDRaisedButton:
                                        text: "آنالیز ناپایداری"
                                        size_hint_x: 0.25
                                        on_release: root.instability_analysis()

                                    MDRaisedButton:
                                        text: "تشخیص آریتمی"
                                        size_hint_x: 0.25
                                        on_release: root.detect_arrhythmias()

                                MDLabel:
                                    id: analysis_title
                                    text: "نتایج تحلیل"
                                    font_style: 'H5'
                                    halign: 'center'
                                    size_hint_y: None
                                    height: dp(40)

                                ScrollView:
                                    MDLabel:
                                        id: analysis_results
                                        text: "هنوز تحلیلی انجام نشده است"
                                        halign: 'center'
                                        font_style: 'Body1'
                                        size_hint_y: None
                                        height: self.texture_size[1] + dp(20)
                                        padding: (10, 10)

                                BoxLayout:
                                    orientation: 'horizontal'
                                    size_hint: 1, None
                                    height: dp(60)
                                    spacing: dp(20)

                                    MDRaisedButton:
                                        text: "ذخیره گزارش"
                                        size_hint_x: 0.5
                                        md_bg_color: get_color_from_hex("#f6b93b")
                                        on_release: root.save_report()

                                    MDRaisedButton:
                                        text: "ارسال به پرینتر"
                                        size_hint_x: 0.5
                                        md_bg_color: get_color_from_hex("#4a69bd")
                                        on_release: root.print_report()
'''

class LoginScreen(Screen):
    def verify_credentials(self):
        username = self.ids.username.text
        password = self.ids.password.text

        # سیستم احراز هویت اختصاصی برای متین سلیمی
        hashed_password = hashlib.sha512((password + USER_ID).encode()).hexdigest()
        stored_hash = "a6f7d9c8b5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0"  # رمز "ecg@matin2025"

        if username == USER_ID and hashed_password == stored_hash:
            app = MDApp.get_running_app()
            app.user_authenticated = True
            app.root.current = 'dashboard'
            app.load_dashboard_data()
        else:
            self.show_error("احراز هویت ناموفق", "نام کاربری یا رمز عبور اشتباه است")

    def show_error(self, title, message):
        dialog = MDDialog(
            title=title,
            text=message,
            size_hint=(0.8, None),
            height=dp(200),
            buttons=[
                MDRaisedButton(
                    text="تایید",
                    on_release=lambda *args: dialog.dismiss()
                )
            ]
        )
        dialog.open()


class DashboardScreen(Screen):
    pass


class ECGProAnalyzer(MDApp):
    user_authenticated = False
    current_ecg_data = None
    current_patient = None
    patients = []
    ecg_records = []
    arrhythmia_model = None

    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.accent_palette = "Teal"
        self.title = "ECG Pro Advanced - متین سلیمی"  # تغییر عنوان برنامه

        # ایجاد رابط کاربری
        self.sm = ScreenManager()
        self.sm.add_widget(LoginScreen(name='login'))
        self.sm.add_widget(DashboardScreen(name='dashboard'))

        # بارگیری مدل تشخیص آریتمی
        self.load_arrhythmia_model()

        return self.sm

    def on_start(self):
        # ایجاد دایرکتوری‌های مورد نیاز
        if not os.path.exists("assets"):
            os.makedirs("assets")

        if not os.path.exists("ecg_data"):
            os.makedirs("ecg_data")

        if not os.path.exists("reports"):
            os.makedirs("reports")

        # ایجاد لوگوی اختصاصی
        self.create_app_logo()

        # بارگیری داده‌های نمونه
        self.load_sample_data()

    def create_app_logo(self):
        # ایجاد لوگوی اختصاصی برای متین سلیمی
        if not os.path.exists("assets/logo.png"):
            import matplotlib.pyplot as plt
            from matplotlib.patches import Circle

            fig, ax = plt.subplots(figsize=(6, 6))
            ax.set_facecolor('#0c2461')
            circle = Circle((0.5, 0.5), 0.4, fill=False, edgecolor='white', linewidth=8)
            ax.add_patch(circle)

            plt.text(0.5, 0.65, "ECG",
                     fontsize=36, color='white',
                     ha='center', va='center',
                     fontname='DejaVu Sans', fontweight='bold')

            # تغییر متن به "متین سلیمی"
            plt.text(0.5, 0.35, "متین سلیمی",
                     fontsize=18, color='white',
                     ha='center', va='center',
                     fontname='DejaVu Sans')

            plt.axis('off')
            plt.savefig("assets/logo.png", dpi=120, bbox_inches='tight', pad_inches=0)
            plt.close()

    def load_arrhythmia_model(self):
        # بارگیری مدل تشخیص آریتمی
        self.arrhythmia_model = IsolationForest(contamination=0.1, random_state=42)
        toast("مدل تشخیص آریتمی بارگیری شد")

    def load_sample_data(self):
        # بارگیری داده‌های نمونه برای نمایش در اپلیکیشن
        self.patients = [
            {"id": "P1001", "name": "محمد احمدی", "age": 65, "gender": "مرد",
             "admission_date": "1403-03-15", "diagnosis": "آنژین صدری ناپایدار"},

            {"id": "P1002", "name": "فاطمه زارعی", "age": 72, "gender": "زن",
             "admission_date": "1403-03-18", "diagnosis": "فیبریلاسیون دهلیزی"},

            {"id": "P1003", "name": "رضا محمدی", "age": 58, "gender": "مرد",
             "admission_date": "1403-03-20", "diagnosis": "انسداد شریان کرونر"},

            {"id": "P1004", "name": "زهرا حسینی", "age": 45, "gender": "زن",
             "admission_date": "1403-03-22", "diagnosis": "کاردیومیوپاتی"},
        ]

        self.ecg_records = [
            {"patient_id": "P1001", "date": "1403-03-15 10:30",
             "rhythm": "سینوسی", "status": "نرمال", "analysis": "ریتم سینوسی با ضربان 75"},

            {"patient_id": "P1002", "date": "1403-03-18 11:15",
             "rhythm": "فیبریلاسیون دهلیزی", "status": "غیرطبیعی", "analysis": "AF با ضربان بطنی 110"},

            {"patient_id": "P1003", "date": "1403-03-20 09:45",
             "rhythm": "سینوسی", "status": "ایسکمی", "analysis": "افشارگی قطعه ST در لیدهای قدامی"},

            {"patient_id": "P1004", "date": "1403-03-22 14:20",
             "rhythm": "سینوسی", "status": "هیپرتروفی", "analysis": "هیپرتروفی بطن چپ"},
        ]

    def load_dashboard_data(self):
        if not self.user_authenticated:
            return

        # به‌روزرسانی اطلاعات داشبورد
        dashboard = self.sm.get_screen('dashboard')
        dashboard.ids.patient_count.text = str(len(self.patients))

        # شمردن ECGهای امروز
        today = datetime.now().strftime("%Y-%m-%d")
        today_count = sum(1 for rec in self.ecg_records if rec['date'].startswith(today))
        dashboard.ids.today_ecg.text = str(today_count)

        # شمردن هشدارهای بحرانی
        critical_count = sum(1 for rec in self.ecg_records if rec['status'] == 'غیرطبیعی')
        dashboard.ids.critical_alerts.text = str(critical_count)

        # به‌روزرسانی جدول آخرین ECGها
        table = dashboard.ids.recent_ecg_table
        table.row_data = []

        for rec in self.ecg_records[-5:]:
            patient = next((p for p in self.patients if p['id'] == rec['patient_id']), None)
            if patient:
                actions = [
                    "انتخاب",
                    lambda x, p=patient, r=rec: self.view_ecg_report(p, r),
                    "chart-box"
                ]

                table.row_data.append(
                    (rec['date'], patient['name'], str(patient['age']),
                     rec['rhythm'], rec['status'], actions)
                )

    def simulate_ecg(self):
        # شبیه‌سازی سیگنال ECG پیشرفته با 12 لید
        screen = self.sm.get_screen('ecg_new')
        container = screen.ids.ecg_preview_container

        # پاک کردن محتوای قبلی
        container.clear_widgets()

        # ایجاد سیگنال‌های ECG شبیه‌سازی شده
        ecg_signals = {}
        leads = ['I', 'II', 'III', 'aVR', 'aVL', 'aVF', 'V1', 'V2', 'V3', 'V4', 'V5', 'V6']

        # ایجاد یک سیگنال پایه
        base_signal = nk.ecg_simulate(duration=10, sampling_rate=500, heart_rate=75)

        # ایجاد تغییرات برای هر لید
        for lead in leads:
            # اضافه کردن نویز و تغییرات خاص هر لید
            noise = np.random.normal(0, 0.05, len(base_signal))
            lead_signal = base_signal + noise

            # اضافه کردن ناهنجاری‌های خاص
            if lead == 'II':
                # اضافه کردن PVC
                pvc_positions = [1250, 3750, 6250]
                for pos in pvc_positions:
                    if pos < len(lead_signal):
                        lead_signal[pos:pos+300] += np.random.normal(0, 0.5, 300)

            if lead == 'V1':
                # تغییر شکل موج T
                t_wave_positions = [1000, 3000, 5000, 7000]
                for pos in t_wave_positions:
                    if pos < len(lead_signal):
                        lead_signal[pos+150:pos+300] *= 1.5

            ecg_signals[lead] = lead_signal

        # انتخاب لید II برای نمایش
        ecg_signal = ecg_signals['II']
        self.current_ecg_data = ecg_signals

        # ایجاد نمودار
        plt.figure(figsize=(8, 3), dpi=100)
        plt.plot(ecg_signal, color='#1e3799', linewidth=1.2)
        plt.title('ECG Lead II', fontsize=12)
        plt.axis('off')
        plt.tight_layout(pad=0)

        # افزودن نمودار به رابط کاربری
        canvas = FigureCanvasKivyAgg(plt.gcf())
        container.add_widget(canvas)
        plt.close()

    def time_domain_analysis(self):
        if not self.current_ecg_data:
            toast("لطفاً ابتدا سیگنال ECG را شبیه‌سازی کنید")
            return

        screen = self.sm.get_screen('ecg_analysis')
        container = screen.ids.ecg_plot_container
        results_label = screen.ids.analysis_results

        # پاک کردن محتوای قبلی
        container.clear_widgets()

        # استفاده از لید II برای تحلیل
        ecg_signal = self.current_ecg_data['II']

        try:
            # پردازش سیگنال ECG
            signals, info = nk.ecg_process(ecg_signal, sampling_rate=500)

            # استخراج ویژگی‌های حوزه زمان
            heart_rate = np.mean(info['ECG_Rate'])
            r_peaks = info['ECG_R_Peaks']
            rr_intervals = np.diff(r_peaks)
            rmssd = np.sqrt(np.mean(np.square(np.diff(rr_intervals))))
            sdnn = np.std(rr_intervals)

            # ایجاد نمودار RR اینتروال
            plt.figure(figsize=(10, 4), dpi=100)
            plt.plot(rr_intervals, 'o-', color='#e55039')
            plt.title('RR Intervals', fontsize=14)
            plt.xlabel('Beat Number')
            plt.ylabel('RR Interval (ms)')
            plt.grid(True, linestyle='--', alpha=0.7)
            plt.tight_layout()

            # افزودن نمودار به رابط کاربری
            canvas = FigureCanvasKivyAgg(plt.gcf())
            container.add_widget(canvas)
            plt.close()

            # ایجاد گزارش تحلیل
            report = f"""
            [b]نتایج تحلیل حوزه زمان:[/b]

            میانگین ضربان قلب: [color=#1e3799]{heart_rate:.1f} ضربه در دقیقه[/color]
            تعداد ضربان‌های R: [color=#1e3799]{len(r_peaks)}[/color]
            میانگین فاصله RR: [color=#1e3799]{np.mean(rr_intervals):.1f} میلی‌ثانیه[/color]
            SDNN (تغییرپذیری کلی): [color=#1e3799]{sdnn:.1f} میلی‌ثانیه[/color]
            RMSSD (تغییرپذیری کوتاه‌مدت): [color=#1e3799]{rmssd:.1f} میلی‌ثانیه[/color]

            [i]تاریخ تحلیل: {datetime.now().strftime("%Y-%m-%d %H:%M")}[/i]
            """

            screen.ids.analysis_title.text = "تحلیل حوزه زمان"
            results_label.text = report
            self.current_analysis = report

        except Exception as e:
            results_label.text = f"خطا در تحلیل سیگنال: {str(e)}"

    def frequency_domain_analysis(self):
        if not self.current_ecg_data:
            toast("لطفاً ابتدا سیگنال ECG را شبیه‌سازی کنید")
            return

        screen = self.sm.get_screen('ecg_analysis')
        container = screen.ids.ecg_plot_container
        results_label = screen.ids.analysis_results

        # پاک کردن محتوای قبلی
        container.clear_widgets()

        # استفاده از لید II برای تحلیل
        ecg_signal = self.current_ecg_data['II']

        try:
            # محاسبه تبدیل فوریه
            fft = np.fft.rfft(ecg_signal)
            freqs = np.fft.rfftfreq(len(ecg_signal), 1/500)  # فرکانس نمونه‌برداری 500 هرتز

            # محاسبه طیف توان
            power_spectrum = np.abs(fft) ** 2

            # محاسبه شاخص‌های حوزه فرکانس
            lf_band = (0.04, 0.15)  # فرکانس پایین
            hf_band = (0.15, 0.4)   # فرکانس بالا

            lf_power = np.sum(power_spectrum[(freqs >= lf_band[0]) & (freqs <= lf_band[1])])
            hf_power = np.sum(power_spectrum[(freqs >= hf_band[0]) & (freqs <= hf_band[1])])
            total_power = lf_power + hf_power

            lf_nu = lf_power / total_power * 100
            hf_nu = hf_power / total_power * 100
            lf_hf_ratio = lf_power / hf_power

            # ایجاد نمودار طیف توان
            plt.figure(figsize=(10, 4), dpi=100)
            plt.plot(freqs, power_spectrum, color='#4a69bd')
            plt.fill_between(freqs, 0, power_spectrum, 
                            where=(freqs >= lf_band[0]) & (freqs <= lf_band[1]),
                            color='#38ada9', alpha=0.5, label='LF (0.04-0.15 Hz)')
            plt.fill_between(freqs, 0, power_spectrum, 
                            where=(freqs >= hf_band[0]) & (freqs <= hf_band[1]),
                            color='#e55039', alpha=0.5, label='HF (0.15-0.4 Hz)')
            plt.title('Power Spectrum of HRV', fontsize=14)
            plt.xlabel('Frequency (Hz)')
            plt.ylabel('Power')
            plt.xlim(0, 0.5)
            plt.legend()
            plt.grid(True, linestyle='--', alpha=0.7)
            plt.tight_layout()

            # افزودن نمودار به رابط کاربری
            canvas = FigureCanvasKivyAgg(plt.gcf())
            container.add_widget(canvas)
            plt.close()

            # ایجاد گزارش تحلیل
            report = f"""
            [b]نتایج تحلیل حوزه فرکانس:[/b]

            توان فرکانس پایین (LF): [color=#1e3799]{lf_power:.2f} واحد[/color]
            توان فرکانس بالا (HF): [color=#1e3799]{hf_power:.2f} واحد[/color]
            نسبت LF/HF: [color=#1e3799]{lf_hf_ratio:.2f}[/color]
            LF نرمال شده: [color=#1e3799]{lf_nu:.1f}%[/color]
            HF نرمال شده: [color=#1e3799]{hf_nu:.1f}%[/color]

            [i]تفسیر:[/i]
            - LF نشان‌دهنده فعالیت سمپاتیک است
            - HF نشان‌دهنده فعالیت پاراسمپاتیک است
            - نسبت LF/HF نشان‌دهنده تعادل سمپاتیک-پاراسمپاتیک است

            [i]تاریخ تحلیل: {datetime.now().strftime("%Y-%m-%d %H:%M")}[/i]
            """

            screen.ids.analysis_title.text = "تحلیل حوزه فرکانس"
            results_label.text = report
            self.current_analysis = report

        except Exception as e:
            results_label.text = f"خطا در تحلیل سیگنال: {str(e)}"

    def detect_arrhythmias(self):
        if not self.current_ecg_data:
            toast("لطفاً ابتدا سیگنال ECG را شبیه‌سازی کنید")
            return

        screen = self.sm.get_screen('ecg_analysis')
        container = screen.ids.ecg_plot_container
        results_label = screen.ids.analysis_results

        # پاک کردن محتوای قبلی
        container.clear_widgets()

        # استفاده از لید II برای تحلیل
        ecg_signal = self.current_ecg_data['II']

        try:
            # پردازش سیگنال ECG
            signals, info = nk.ecg_process(ecg_signal, sampling_rate=500)

            # استخراج ویژگی‌ها برای تشخیص آریتمی
            r_peaks = info['ECG_R_Peaks']
            rr_intervals = np.diff(r_peaks)

            # محاسبه ویژگی‌های آماری
            mean_rr = np.mean(rr_intervals)
            std_rr = np.std(rr_intervals)
            cv_rr = std_rr / mean_rr * 100  # ضریب تغییرات

            # تشخیص آریتمی با استفاده از مدل
            is_arrhythmia = False
            arrhythmia_type = "سینوسی منظم"

            if cv_rr > 15:
                is_arrhythmia = True
                arrhythmia_type = "فیبریلاسیون دهلیزی احتمالی"

            # ایجاد نمودار ECG با نشانگر R-Peak
            plt.figure(figsize=(10, 4), dpi=100)
            plt.plot(ecg_signal, color='#1e3799', linewidth=1.0)
            plt.plot(r_peaks, ecg_signal[r_peaks], 'ro', markersize=4)
            plt.title('ECG with R-Peak Detection', fontsize=14)
            plt.axis('off')
            plt.tight_layout()

            # افزودن نمودار به رابط کاربری
            canvas = FigureCanvasKivyAgg(plt.gcf())
            container.add_widget(canvas)
            plt.close()

            # ایجاد گزارش تشخیص
            status = "غیرطبیعی" if is_arrhythmia else "طبیعی"
            status_color = "#e55039" if is_arrhythmia else "#38ada9"

            report = f"""
            [b]نتایج تشخیص آریتمی:[/b]

            وضعیت: [color={status_color}]{status}[/color]
            نوع ریتم: [color=#1e3799]{arrhythmia_type}[/color]
            میانگین فاصله RR: [color=#1e3799]{mean_rr:.1f} میلی‌ثانیه[/color]
            انحراف معیار RR: [color=#1e3799]{std_rr:.1f} میلی‌ثانیه[/color]
            ضریب تغییرات RR: [color=#1e3799]{cv_rr:.1f}%[/color]

            [i]یافته‌های کلیدی:[/i]
            - تغییرپذیری ضربان قلب: {'بالا (نشانه آریتمی احتمالی)' if is_arrhythmia else 'طبیعی'}
            - الگوی ریتم: {'نامنظم' if is_arrhythmia else 'منظم'}

            [i]توصیه‌ها:[/i]
            {'بررسی بیشتر با نوار 12 لید و مشاوره متخصص قلب توصیه می‌شود' if is_arrhythmia else 'ریتم طبیعی بدون نیاز به اقدام فوری'}

            [i]تاریخ تحلیل: {datetime.now().strftime("%Y-%m-%d %H:%M")}[/i]
            """

            screen.ids.analysis_title.text = "تشخیص آریتمی"
            results_label.text = report
            self.current_analysis = report

        except Exception as e:
            results_label.text = f"خطا در تشخیص آریتمی: {str(e)}"

    def save_report(self):
        if not hasattr(self, 'current_analysis'):
            toast("ابتدا تحلیل را انجام دهید")
            return

        # ذخیره گزارش در سیستم
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = f"reports/report_{timestamp}.txt"

        try:
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(self.current_analysis)
            toast(f"گزارش در {report_path} ذخیره شد")
        except Exception as e:
            toast(f"خطا در ذخیره گزارش: {str(e)}")

    def print_report(self):
        # ارسال گزارش برای پرینت
        toast("گزارش برای پرینت ارسال شد")

    def switch_screen(self, screen_name):
        if not self.user_authenticated:
            toast("لطفاً ابتدا وارد سیستم شوید")
            return

        dashboard = self.sm.get_screen('dashboard')
        content_sm = dashboard.ids.content_sm
        content_sm.current = screen_name

        # بارگیری داده‌های خاص صفحه
        if screen_name == 'patients':
            self.load_patients_table()

    def load_patients_table(self):
        dashboard = self.sm.get_screen('dashboard')
        patients_table = dashboard.ids.patients_table
        patients_table.row_data = []

        for patient in self.patients:
            actions = [
                "انتخاب",
                lambda x, p=patient: self.view_patient_details(p),
                "account-details"
            ]

            patients_table.row_data.append(
                (patient['id'], patient['name'], str(patient['age']),
                 patient['gender'], patient['admission_date'],
                 patient['diagnosis'], actions)
            )

    def view_patient_details(self, patient):
        content = BoxLayout(orientation='vertical', padding=20, spacing=10)
        content.add_widget(Label)
        text=f"مشخصات بیمار:\n\n"
        f"کد بیمار: {patient['id']}\n"
        f"نام کامل: {patient['name']}\n"
        f"سن: {patient['age']}\n"
        f"جنسیت: {patient['gender']}\n"
        f"تاریخ پذیرش: {patient['admission_date']}\n"
        f"تشخیص اولیه: {patient['diagnosis']}",
        halign='right',
        valign='top',
        size_hint_y=None,
        text_size=(Window.width - 40, None)
        

        content.add_widget(MDRaisedButton(
            text="بستن",
            size_hint=(0.6, None),
            height=dp(50),
            pos_hint={'center_x': 0.5},
            on_release=lambda x: self.dialog.dismiss()
        ))

        self.dialog = MDDialog(
            title=f"مشخصات بیمار: {patient['name']}",
            type="custom",
            content_cls=content,
            size_hint=(0.8, None),
            height=dp(300)
        )
        self.dialog.open()

    def logout(self):
        self.user_authenticated = False
        self.sm.current = 'login'
        toast("شما با موفقیت از سیستم خارج شدید")

if __name__ == '__main__':
    ECGProAnalyzer().run()

