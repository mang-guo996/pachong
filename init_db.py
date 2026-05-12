from app import create_app
from models.models import db




def init_database():
    """初始化数据库"""
    app = create_app()

    with app.app_context():
        print('[初始化] 创建数据库表...')
        db.drop_all() # 先清空现有数据
        db.create_all()
        print('[初始化] 数据库初始化完成！表已清空并重建。')


if __name__ == '__main__':
    init_database()
