import sqlite3 as sql

# CREATE (создание таблиц, функций, схем и.т.д)
# INSERT (вставить новую запись в таблицу)
# UPDATE (обновить существующую(-ие) записи)
# DELETE (удалить из таблицы записи)
# SELECT (достать из таблиці записи)

class DBmanager:
    def __init__(self, db_name):
        self.db_name = db_name

        self.connection = None
        self.cursor = None

    def connect(self):
        self.connection = sql.connect(self.db_name)
        self.cursor = self.connection.cursor()

    def disconnect(self):
        self.cursor.close()
        self.connection.close()

    def execute(self, query, args=[], fetch_count=-1):
        self.connect()
        try:
            self.cursor.execute("""PRAGMA foreign_keys=on""")
            self.cursor.execute(query, args)
            self.connection.commit()
            print(f"Виконання запиту\n{query}\nпройшло успішно!")

            if fetch_count == -1:
                return self.cursor.fetchall()
            elif fetch_count == 1:
                return self.cursor.fetchone()
            else:
                return self.cursor.fetchmany(fetch_count)

        except Exception as e:
            print(f"При виконанні запита\n{query}\nвиникла помилка!\nПомилка: {e}")
            self.connection.rollback()
        self.disconnect()

    def create_tables(self):

        create_table_accaunts = (
            """
            CREATE TABLE "Користувачі" (
                "номер"	INTEGER NOT NULL,
                "логін"	VARCHAR(255) UNIQUE NOT NULL,
                "пароль" VARCHAR(255) NOT NULL,
                "імя" VARCHAR(100) NOT NULL,
                "опис" TEXT,
                "тип" TEXT NOT NULL CHECK(тип IN ("Фрілансер", "Роботодавець")),
                "створений"	TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                "оновлений"	TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY("номер" AUTOINCREMENT)
            );
            """
        )

        self.execute(create_table_accaunts)

        create_table_projects = (
            """
            CREATE TABLE "Проєкти" (
                "номер"	INTEGER NOT NULL,
                "автор"	INT REFERENCES Користувачі(імя),
                "назва"	VARCHAR(200) NOT NULL,
                "опис" TEXT NOT NULL,
                "бюджет" TEXT,
                "статус" TEXT NOT NULL CHECK(статус IN ("Заявки приймаються", "У процесі", "Завершено", "Скасовано")) DEFAULT "Заявки приймаються", 
                "створений"	TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                "оновлений"	TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY("номер" AUTOINCREMENT)
            );
            """
        )

        self.execute(create_table_projects)

        create_table_applications = (
            """
            CREATE TABLE "Заявки" (
               "номер" INTEGER NOT NULL UNIQUE,
               "відправник" TEXT NOT NULL,
               "отримувач" TEXT NOT NULL,
               "текст" TEXT NOT NULL,
               "створений" 	TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
               PRIMARY KEY("номер" AUTOINCREMENT)
            );
            """
        )

        self.execute(create_table_applications)

    def delete_tables(self):
        self.execute("""DROP TABLE Користувачі""")
        self.execute("""DROP TABLE Проєкти""")
        self.execute("""DROP TABLE Заявки""")

    def add_user(self, login, password, name, description, type):
        self.connect()

        self.cursor.execute(
            """
            INSERT INTO Користувачі (логін, пароль, імя, опис, тип) VALUES (?, ?, ?, ?, ?)
            """, [login, password, name, description, type])
        self.connection.commit()

        self.disconnect()

    def check_is_user_exists(self, login):
        self.connect()

        self.cursor.execute(
            """
            SELECT * FROM Користувачі WHERE логін = ?
            """, [login])
        data = self.cursor.fetchone()

        self.disconnect()

        return data is not None

    def check_is_right_userdata(self, login, password):
        self.connect()

        self.cursor.execute(
            """
            SELECT * FROM Користувачі WHERE логін = ? AND пароль = ?
            """, [login, password]
        )
        data = self.cursor.fetchone()

        self.disconnect()

        return data is not None

    def get_freelancers(self):
        self.connect()

        self.cursor.execute(
            """
            SELECT * FROM Користувачі
            WHERE "тип" = "Фрілансер";
            """
        )
        data = self.cursor.fetchall()

        self.disconnect()

        return data

    def add_projects(self, author, title, description, budget):
        self.connect()

        self.cursor.execute(
            """
            INSERT INTO Проєкти(автор, назва, опис, бюджет) 
            VALUES (?, ?, ?, ?)
            """, [author, title, description, budget]
        )
        self.connection.commit()

        self.disconnect()

    def get_projects(self):
        self.connect()

        self.cursor.execute(
            """
            SELECT * FROM Проєкти
            """
        )
        data = self.cursor.fetchall()

        self.disconnect()

        return data

    def add_applications(self, sender_id, recipient_id, description):
        self.connect()
        self.cursor.execute(
            """
            INSERT INTO Заявки (відправник, отримувач, текст) 
            VALUES (?, ?, ?)
            """, [sender_id, recipient_id, description]
        )
        self.connection.commit()
        self.disconnect()

if __name__ == "__main__":
    print("НАЛАШТУВАННЯ БАЗИ ДАНИХ!")
    db = DBmanager("database.db")

    db.connect()

    print("\nВИДАЛЕННЯ СТАРИХ ТАБЛИЦЬ")
    db.delete_tables()

    print("\nСТВОРЕННЯ ТАБЛИЦЬ")
    db.create_tables()

    db.disconnect()