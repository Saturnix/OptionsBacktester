from peewee import *

db = SqliteDatabase("C:/Users/Joseph/PycharmProjects/SketchBook/Database/database.db")


class BaseModel(Model):
    class Meta:
        database = db
