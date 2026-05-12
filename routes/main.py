"""
主页路由
处理首页、专业列表、高校列表、搜索等页面
"""
from flask import Blueprint, render_template, request
from models.models import db, University, Major, AdmissionScore, Popularity
from sqlalchemy import func, desc

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """首页 - 概览仪表盘"""
    uni_count = University.query.count()
    major_count = Major.query.count()
    score_count = AdmissionScore.query.count()

    # 获取最新年份的高校录取分 TOP10
    latest_year = db.session.query(func.max(AdmissionScore.year)).scalar() or 2025
    top_majors = db.session.query(
        University.name, AdmissionScore.score_min
    ).join(AdmissionScore, University.id == AdmissionScore.university_id).filter(
        AdmissionScore.year == latest_year
    ).order_by(desc(AdmissionScore.score_min)).limit(10).all()

    # 平均分数
    avg_heat = db.session.query(func.avg(AdmissionScore.score_min)).filter(
        AdmissionScore.year == latest_year
    ).scalar() or 0

    return render_template('index.html',
                           uni_count=uni_count,
                           major_count=major_count,
                           score_count=score_count,
                           avg_heat=round(avg_heat, 1),
                           top_majors=top_majors,
                           latest_year=latest_year)



@main_bp.route('/majors')
def majors():
    """专业列表页"""
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', '')
    discipline = request.args.get('discipline', '')

    query = Major.query

    if category:
        query = query.filter(Major.category == category)
    if discipline:
        query = query.filter(Major.discipline == discipline)

    pagination = query.order_by(Major.name).paginate(page=page, per_page=20, error_out=False)

    # 获取筛选选项
    categories = db.session.query(Major.category).distinct().order_by(Major.category).all()
    disciplines = db.session.query(Major.discipline).distinct().order_by(Major.discipline).all()

    return render_template('majors.html',
                           pagination=pagination,
                           categories=[c[0] for c in categories],
                           disciplines=[d[0] for d in disciplines],
                           current_category=category,
                           current_discipline=discipline)


@main_bp.route('/major/<int:major_id>')
def major_detail(major_id):
    """专业详情页"""
    major = Major.query.get_or_404(major_id)

    # 获取热度趋势
    popularity = Popularity.query.filter_by(major_id=major_id).order_by(Popularity.year).all()

    # 获取该专业的录取分数（按高校排名取前20）
    scores = db.session.query(
        AdmissionScore, University.name, University.ranking
    ).join(University).filter(
        AdmissionScore.major_id == major_id,
        AdmissionScore.year == 2024
    ).order_by(University.ranking).limit(20).all()

    return render_template('major_detail.html',
                           major=major,
                           popularity=popularity,
                           scores=scores)


@main_bp.route('/universities')
def universities():
    """高校列表页"""
    page = request.args.get('page', 1, type=int)
    level = request.args.get('level', '')
    province = request.args.get('province', '')
    year = request.args.get('year', '2025')

    query = University.query

    if level == '985':
        query = query.filter(University.is_985 == True)
    elif level == '211':
        query = query.filter(University.is_211 == True)
    elif level == '双一流':
        query = query.filter(University.is_double_first_class == True)

    if province:
        query = query.filter(University.province == province)

    pagination = query.order_by(University.ranking).paginate(page=page, per_page=20, error_out=False)

    provinces = db.session.query(University.province).distinct().order_by(University.province).all()

    return render_template('universities.html',
                           pagination=pagination,
                           provinces=[p[0] for p in provinces],
                           current_level=level,
                           current_province=province,
                           current_year=year)



@main_bp.route('/search')
def search():
    """搜索页"""
    keyword = request.args.get('q', '').strip()

    major_results = []
    uni_results = []

    if keyword:
        major_results = Major.query.filter(
            Major.name.contains(keyword) | Major.category.contains(keyword)
        ).limit(20).all()

        uni_results = University.query.filter(
            University.name.contains(keyword) | University.province.contains(keyword)
        ).limit(20).all()

    return render_template('search.html',
                           keyword=keyword,
                           major_results=major_results,
                           uni_results=uni_results)
