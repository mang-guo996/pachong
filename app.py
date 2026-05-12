"""
Flask 应用主入口
高校专业报考热度分析系统
"""
import os
from flask import Flask
from config import Config
from models.models import db


def create_app():
    """创建 Flask 应用实例"""
    app = Flask(__name__)
    app.config.from_object(Config)

    # 确保数据目录存在
    data_dir = os.path.join(app.root_path, 'data')
    os.makedirs(data_dir, exist_ok=True)

    # 初始化数据库
    db.init_app(app)

    # 注册蓝图
    from routes.main import main_bp
    from routes.analysis import analysis_bp
    from routes.api import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(api_bp)

    return app


if __name__ == '__main__':
    app = create_app()

    with app.app_context():
        db.create_all()

    print('=' * 50)
    print('[OK] 高校专业报考热度分析系统已启动')
    print('访问地址: http://127.0.0.1:5000')
    print('=' * 50)

    app.run(debug=True, host='0.0.0.0', port=5000)
