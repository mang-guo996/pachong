"""
数据模型定义
定义高校、专业、录取分数、热度等数据模型
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class University(db.Model):
    """高校信息模型"""
    __tablename__ = 'universities'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True, comment='学校名称')
    province = db.Column(db.String(20), nullable=False, comment='所在省份')
    city = db.Column(db.String(30), comment='所在城市')
    type = db.Column(db.String(20), comment='学校类型(综合/理工/师范等)')
    level = db.Column(db.String(20), comment='层次(985/211/双一流/普通)')
    is_985 = db.Column(db.Boolean, default=False, comment='是否985')
    is_211 = db.Column(db.Boolean, default=False, comment='是否211')
    is_double_first_class = db.Column(db.Boolean, default=False, comment='是否双一流')
    ranking = db.Column(db.Integer, comment='综合排名')
    website = db.Column(db.String(200), comment='官网')
    created_at = db.Column(db.DateTime, default=datetime.now)

    # 关联
    admissions = db.relationship('AdmissionScore', backref='university', lazy='dynamic')

    def __repr__(self):
        return f'<University {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'province': self.province,
            'city': self.city,
            'type': self.type,
            'level': self.level,
            'is_985': self.is_985,
            'is_211': self.is_211,
            'is_double_first_class': self.is_double_first_class,
            'ranking': self.ranking,
        }


class Major(db.Model):
    """专业信息模型"""
    __tablename__ = 'majors'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, comment='专业名称')
    code = db.Column(db.String(20), comment='专业代码')
    category = db.Column(db.String(50), nullable=False, comment='专业类别(计算机类/经济学类等)')
    discipline = db.Column(db.String(50), nullable=False, comment='学科门类(工学/理学/文学等)')
    degree_type = db.Column(db.String(20), comment='学位类型(工学/理学/文学学士等)')
    duration = db.Column(db.Integer, default=4, comment='学制(年)')
    description = db.Column(db.Text, comment='专业简介')
    created_at = db.Column(db.DateTime, default=datetime.now)

    # 关联
    admissions = db.relationship('AdmissionScore', backref='major', lazy='dynamic')
    popularity = db.relationship('Popularity', backref='major', lazy='dynamic')

    def __repr__(self):
        return f'<Major {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'category': self.category,
            'discipline': self.discipline,
            'degree_type': self.degree_type,
            'duration': self.duration,
            'description': self.description,
        }


class AdmissionScore(db.Model):
    """录取分数模型"""
    __tablename__ = 'admission_scores'

    id = db.Column(db.Integer, primary_key=True)
    university_id = db.Column(db.Integer, db.ForeignKey('universities.id'), nullable=False)
    major_id = db.Column(db.Integer, db.ForeignKey('majors.id'), nullable=False)
    year = db.Column(db.Integer, nullable=False, comment='录取年份')
    province = db.Column(db.String(20), nullable=False, comment='招生省份')
    batch = db.Column(db.String(20), default='本科一批', comment='录取批次')
    score_liberal = db.Column(db.Integer, comment='文科录取分数线')
    score_science = db.Column(db.Integer, comment='理科录取分数线')
    score_min = db.Column(db.Integer, comment='最低录取分')
    score_max = db.Column(db.Integer, comment='最高录取分')
    score_avg = db.Column(db.Integer, comment='平均录取分')
    enrollment = db.Column(db.Integer, comment='录取人数')
    applicants = db.Column(db.Integer, comment='报考人数')
    created_at = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f'<AdmissionScore {self.university_id}-{self.major_id}-{self.year}>'

    def to_dict(self):
        return {
            'id': self.id,
            'university_id': self.university_id,
            'major_id': self.major_id,
            'year': self.year,
            'province': self.province,
            'batch': self.batch,
            'score_liberal': self.score_liberal,
            'score_science': self.score_science,
            'score_min': self.score_min,
            'score_max': self.score_max,
            'score_avg': self.score_avg,
            'enrollment': self.enrollment,
            'applicants': self.applicants,
        }


class Popularity(db.Model):
    """专业报考热度模型"""
    __tablename__ = 'popularity'

    id = db.Column(db.Integer, primary_key=True)
    major_id = db.Column(db.Integer, db.ForeignKey('majors.id'), nullable=False)
    year = db.Column(db.Integer, nullable=False, comment='年份')
    search_index = db.Column(db.Float, comment='搜索热度指数')
    attention_count = db.Column(db.Integer, comment='关注人数')
    application_count = db.Column(db.Integer, comment='报考人数')
    enrollment_count = db.Column(db.Integer, comment='录取人数')
    application_ratio = db.Column(db.Float, comment='报录比')
    heat_score = db.Column(db.Float, comment='综合热度分(0-100)')
    created_at = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f'<Popularity {self.major_id}-{self.year}>'

    def to_dict(self):
        return {
            'id': self.id,
            'major_id': self.major_id,
            'year': self.year,
            'search_index': self.search_index,
            'attention_count': self.attention_count,
            'application_count': self.application_count,
            'enrollment_count': self.enrollment_count,
            'application_ratio': self.application_ratio,
            'heat_score': self.heat_score,
        }


class CrawlLog(db.Model):
    """爬虫日志模型"""
    __tablename__ = 'crawl_logs'

    id = db.Column(db.Integer, primary_key=True)
    task_name = db.Column(db.String(100), comment='任务名称')
    url = db.Column(db.String(500), comment='爬取URL')
    status = db.Column(db.String(20), comment='状态(success/failed)')
    records_count = db.Column(db.Integer, default=0, comment='采集记录数')
    error_message = db.Column(db.Text, comment='错误信息')
    duration = db.Column(db.Float, comment='耗时(秒)')
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'task_name': self.task_name,
            'url': self.url,
            'status': self.status,
            'records_count': self.records_count,
            'duration': self.duration,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }
