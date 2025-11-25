import pymysql
from pymysql.cursors import DictCursor
from .config import DB_HOST, DB_NAME

class Database:
    def __init__(self, user, password):
        self.user = user
        self.password = password
        self.conn = None

    def connect(self):
        if not self.conn:
            self.conn = pymysql.connect(
                host=DB_HOST,
                user=self.user,
                password=self.password,
                database=DB_NAME,
                cursorclass=DictCursor,
                autocommit=True
            )

    def cursor(self):
        self.connect()
        return self.conn.cursor()

db = Database("s3sasika", "password")   # global db instance

def init_db(user, password):
    global db
    db = Database(user, password)
    db.connect()
