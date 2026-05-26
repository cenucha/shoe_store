import sys
import mysql.connector
from PyQt6 import QtGui, QtCore, QtWidgets

from mysql.connector import Error
from PyQt6.QtWidgets import QDialog, QApplication, QMessageBox


from database import create_connection
from login import Ui_Login
from main_client import Ui_Main_Client
connection = create_connection()

class Main(QDialog, Ui_Login):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.pushButton.clicked.connect(self.check_user)
        self.pushButton_2.clicked.connect(self.show_client_window)

    def check_user(self):
        try:
            login = self.lineEdit_3.text()
            password = self.lineEdit_2.text()
            if connection:
                cursor = connection.cursor()
                cursor.execute("SELECT user_id, login, password, role FROM user WHERE login = %s", (login,))

                rows = cursor.fetchone()

                if not rows:
                    QMessageBox.warning(self, f'Ошибка', 'Пользователь с таким логином не найден')
                elif password != rows[2]:
                    QMessageBox.warning(self, f'Ошибка', 'Неверный пароль')
                else:
                    id_client = rows[0]
                    cursor.execute("SELECT name FROM user WHERE login = %s", (login,))
                    name = cursor.fetchone()[0]
                    QMessageBox.information(self, f'Успешно', f'Добро пожаловать, {name}')
                    self.show_client_window(id_client)

        except Exception as e:
            print(e)
    def show_client_window(self, id_client):
        user_data = {
            'id_client': id_client
        }
        self.new_window = Client(user_data)
        self.new_window.show()
        self.close()


class Client(QDialog, Ui_Main_Client):
    def __init__(self, user_info):
        super().__init__()
        self.setupUi(self)
        try:
            self.user_info = user_info
            print(user_info)
            cursor = connection.cursor()
            if user_info['id_client']:
                cursor.execute("SELECT role_title, surname, name, lastname FROM user JOIN role_user ON role_user.role_id = user.role WHERE user_id = %s", (user_info['id_client'],))
                rows = cursor.fetchone()
                self.label_2.setText(f'{rows[0]}: {rows[1]} {rows[2]} {rows[3]}')
            else:
                self.label_2.setText(f'Гость')
            self.pushButton_3.clicked.connect(self.exit)
            self.create_cards_product()

            cursor.execute(
                "SELECT role FROM user WHERE user_id = %s",
                (user_info['id_client'],))
            rows = cursor.fetchone()
            cursor.execute("""SELECT provider_title FROM provider""")
            provider = cursor.fetchall()
            print(provider)
            if int(rows[0]) == 3 or int(rows[0]) == 2:
                self.comboBox = QtWidgets.QComboBox(self)
                self.comboBox.setGeometry(QtCore.QRect(120, 80, 131, 22))
                self.comboBox.setObjectName("comboBox")
                self.comboBox.setStyleSheet("""color: black;""")
                self.comboBox.clear()
                self.comboBox.addItems(["По возрастанию", "По убыванию"])
                #self.comboBox.currentIndexChanged.connect(self.sort)
                self.label_3 = QtWidgets.QLabel(self)
                self.label_3.setGeometry(QtCore.QRect(120, 40, 131, 31))
                self.label_3.setText("Сортировка")
                font = QtGui.QFont()
                font.setFamily("Times New Roman")
                font.setPointSize(16)
                self.label_3.setFont(font)
                self.label_3.setStyleSheet("color: black;")
                self.label_3.setAlignment(
                    QtCore.Qt.AlignmentFlag.AlignLeading | QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignVCenter)
                self.label_3.setWordWrap(True)
                self.label_3.setObjectName("label_3")
                self.label_4 = QtWidgets.QLabel(self)
                self.label_4.setGeometry(QtCore.QRect(280, 40, 131, 31))
                font = QtGui.QFont()
                font.setFamily("Times New Roman")
                font.setPointSize(16)
                self.label_4.setFont(font)
                self.label_4.setStyleSheet("color: black;")
                self.label_4.setText("Фильтрация")
                self.label_4.setAlignment(
                    QtCore.Qt.AlignmentFlag.AlignLeading | QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignVCenter)
                self.label_4.setWordWrap(True)
                self.label_4.setObjectName("label_4")
                self.comboBox_2 = QtWidgets.QComboBox(self)
                self.comboBox_2.setGeometry(QtCore.QRect(280, 80, 131, 22))
                self.comboBox_2.setObjectName("comboBox_2")
                self.comboBox_2.clear()
                self.comboBox_2.addItem("Все поставщики")
                for prov in provider:
                    self.comboBox_2.addItem(prov[0])
                self.textEdit = QtWidgets.QTextEdit()
                self.textEdit.setGeometry(QtCore.QRect(430, 80, 541, 21))
                self.textEdit.setObjectName("textEdit")

        except Exception as e:
            print(e)


    def create_cards_product(self):

        cursor = connection.cursor()
        cursor.execute("""
          SELECT  article, category_title, product.title, description, fabricator_title, provider_title, product.price, unit_title, product.count, photo, discount
          FROM product
          JOIN category_product ON category_product.category_id = product.category
          JOIN fabricator ON fabricator.fabricator_id = product.fabricator
          JOIN provider ON provider.provider_id = product.provider
          JOIN unit ON unit.unit_id = product.unit;
          """)
        products = cursor.fetchall()
        for product in products:
            product_card = self.create_product_card(product)
            self.main_layout.addWidget(product_card)


    def create_product_card(self, product_data):
        (
            product_id, category, name, description,
            fabricator, provider, price, unit, count, photo, discount
        ) = product_data
        card_layout = QtWidgets.QHBoxLayout()
        card_layout.setObjectName(f"card_layout_{product_id}")
        # изображение товара
        image_label = QtWidgets.QLabel()
        image_label.setMinimumSize(QtCore.QSize(250, 250))
        image_label.setMaximumSize(QtCore.QSize(250, 250))
        image_label.setText("")

        pixmap = QtGui.QPixmap(photo)
        if pixmap.isNull():
            pixmap = QtGui.QPixmap("picture.png")

        image_label.setPixmap(pixmap)
        image_label.setScaledContents(True)
        card_layout.addWidget(image_label)

        # информация о товаре
        info_layout = QtWidgets.QVBoxLayout()

        #заголовок
        title_label = QtWidgets.QLabel()
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(16)
        font.setBold(True)
        title_label.setFont(font)
        title_label.setStyleSheet("color: black;")
        title_label.setText(f"{category} | {name}")
        title_label.setWordWrap(True)
        title_label.setObjectName(f"title_label_{product_id}")
        info_layout.addWidget(title_label)

        #описание товара
        desc_label = QtWidgets.QLabel()
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(14)
        desc_label.setFont(font)
        desc_label.setStyleSheet("color: black;")
        desc_label.setText(f"Описание товара: {description}")
        desc_label.setWordWrap(True)
        desc_label.setObjectName(f"desc_label_{product_id}")
        info_layout.addWidget(desc_label)

        # производитель
        fab_label = QtWidgets.QLabel()
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(14)
        fab_label.setFont(font)
        fab_label.setStyleSheet("color: black;")
        fab_label.setText(f"Производитель: {fabricator}")
        fab_label.setWordWrap(True)
        fab_label.setObjectName(f"fab_label_{product_id}")
        info_layout.addWidget(fab_label)

        # поставщик
        prov_label = QtWidgets.QLabel()
        prov_label.setFont(font)
        prov_label.setStyleSheet("color: black;")
        prov_label.setText(f"Поставщик: {provider}")
        prov_label.setWordWrap(True)
        prov_label.setObjectName(f"prov_label_{product_id}")
        info_layout.addWidget(prov_label)

        # цена
        price_label = QtWidgets.QLabel()
        price_label.setFont(font)
        price_label.setStyleSheet("color: black;")
        if discount:
            d_price = price - price*discount/100
            price_label.setText(f'Цена: <span style="color:red;text-decoration: line-through">{price}</span> {d_price}')
        else:
            price_label.setText(f"Цена: {price}")
        price_label.setWordWrap(True)
        price_label.setObjectName(f"price_label_{product_id}")
        info_layout.addWidget(price_label)

        # единица измерения
        unit_label = QtWidgets.QLabel()
        unit_label.setFont(font)
        unit_label.setStyleSheet("color: black;")
        unit_label.setText(f"Единица измерения: {unit}")
        unit_label.setWordWrap(True)
        unit_label.setObjectName(f"unit_label_{product_id}")
        info_layout.addWidget(unit_label)

        # количество на складе
        count_label = QtWidgets.QLabel()
        count_label.setFont(font)
        count_label.setStyleSheet("color: black;")
        count_label.setText(f"Количество на складе: {count}")
        count_label.setWordWrap(True)
        count_label.setObjectName(f"count_label_{product_id}")
        info_layout.addWidget(count_label)

        card_layout.addLayout(info_layout)

        #скидка
        discount_label = QtWidgets.QLabel()
        discount_label.setMinimumSize(QtCore.QSize(210, 140))
        discount_label.setMaximumSize(QtCore.QSize(210, 140))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(24)
        discount_label.setFont(font)
        discount_label.setStyleSheet("color: #7FFF00;\nborder: 1px solid #7FFF00;")
        discount_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        if discount and discount > 0:
            discount_label.setText(f"Скидка: {discount}%")
        else:
            discount_label.setText("Скидка: 0%")

        card_layout.addWidget(discount_label)

        spacer = QtWidgets.QSpacerItem(20, 10,
                                       QtWidgets.QSizePolicy.Policy.Minimum,
                                       QtWidgets.QSizePolicy.Policy.Fixed)

        container_widget = QtWidgets.QWidget(self)
        container_widget.setLayout(card_layout)

        container_widget.setStyleSheet("""
                    QWidget {
                        background-color: white;
                        margin: 5px;
                        padding: 5px;
                    }
                """)
        if int(discount) > 15:
            price_label.setStyleSheet("""
                                    background-color: #2E8B57;
                            """)
        if int(count) == 0:
            count_label.setStyleSheet("""
                                    background-color: blue;
                            """)

        return container_widget

    def clear_layout(self, layout):
        if layout is not None:
            while layout.count():
                item = layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()


    def exit(self):
        self.new_window = Main()
        self.new_window.show()
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ico = QtGui.QIcon("Icon.JPG")
    app.setWindowIcon(ico)
    window = Main()
    window.show()
    sys.exit(app.exec())
