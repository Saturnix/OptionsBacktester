from peewee import *
from Database.Models import *
db = SqliteDatabase("C:/Users/Joseph/Documents/Visual Studio 2017/Projects/SketchBook/SketchBook/Database/database.db")
db.connect()
db.create_tables([SymbolModel, EquityModel, OptionModel])