"""
API 接口路由
为前端 ECharts 图表提供 JSON 数据
"""
from flask import Blueprint, jsonify, request
from models.models import db, University, Major, AdmissionScore, Popularity
from sqlalchemy import func, desc

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/top_majors')
def top_majors():
    """热门高校排行 (按分数)"""
    n = request.args.get('n', 10, type=int)
    year = request.args.get('year', type=int)
    if not year:
        year = db.session.query(func.max(AdmissionScore.year)).scalar() or 2025

    results = db.session.query(
        University.name, AdmissionScore.score_min
    ).join(AdmissionScore, University.id == AdmissionScore.university_id).filter(
        AdmissionScore.year == year
    ).order_by(desc(AdmissionScore.score_min)).limit(n).all()

    return jsonify({
        'names': [r[0] for r in results],
        'categories': ['高校' for _ in results],
        'scores': [r[1] for r in results],
        'search_index': [r[1] for r in results], # 用分数代替索引
    })



@api_bp.route('/trend/<int:major_id>')
def major_trend(major_id):
    """专业热度趋势"""
    results = Popularity.query.filter_by(major_id=major_id).order_by(Popularity.year).all()
    return jsonify({
        'years': [r.year for r in results],
        'heat_scores': [r.heat_score for r in results],
        'search_index': [r.search_index for r in results],
        'attention': [r.attention_count for r in results],
        'application_ratio': [r.application_ratio for r in results],
    })


@api_bp.route('/category_stats')
def category_stats():
    """各专业类别统计 (按分数)"""
    year = request.args.get('year', type=int)
    if not year:
        year = db.session.query(func.max(AdmissionScore.year)).scalar() or 2025

    results = db.session.query(
        Major.category,
        func.avg(AdmissionScore.score_min).label('avg_heat'),
        func.count(Major.id).label('count')
    ).join(AdmissionScore, Major.id == AdmissionScore.major_id).filter(
        AdmissionScore.year == year
    ).group_by(Major.category).order_by(desc('avg_heat')).all()

    return jsonify({
        'categories': [r[0] for r in results],
        'avg_heat': [round(r[1], 1) if r[1] else 0 for r in results],
        'counts': [r[2] for r in results],
    })



@api_bp.route('/discipline_stats')
def discipline_stats():
    """各省份平均分统计"""
    year = request.args.get('year', type=int)
    if not year:
        year = db.session.query(func.max(AdmissionScore.year)).scalar() or 2025

    results = db.session.query(
        AdmissionScore.province,
        func.avg(AdmissionScore.score_min).label('avg_heat'),
        func.count(AdmissionScore.id).label('count')
    ).filter(
        AdmissionScore.year == year
    ).group_by(AdmissionScore.province).order_by(desc('avg_heat')).all()

    return jsonify({
        'disciplines': [r[0] for r in results],
        'avg_heat': [round(r[1], 1) if r[1] else 0 for r in results],
        'counts': [r[2] for r in results],
    })



@api_bp.route('/province_heatmap')
def province_heatmap():
    """各省份高校数量及平均分"""
    results = db.session.query(
        University.province,
        func.count(University.id).label('uni_count'),
    ).group_by(University.province).all()

    # 各省份平均录取分
    score_results = db.session.query(
        AdmissionScore.province,
        func.avg(AdmissionScore.score_science).label('avg_score'),
    ).group_by(AdmissionScore.province).all()

    score_map = {r[0]: round(r[1], 1) for r in score_results if r[1]}

    return jsonify({
        'provinces': [r[0] for r in results],
        'uni_counts': [r[1] for r in results],
        'avg_scores': [score_map.get(r[0], 0) for r in results],
    })


@api_bp.route('/score_distribution')
def score_distribution():
    """分数分布统计"""
    year = request.args.get('year', type=int)
    if not year:
        year = db.session.query(func.max(AdmissionScore.year)).scalar() or 2024

    results = db.session.query(AdmissionScore.score_science).filter(
        AdmissionScore.year == year,
        AdmissionScore.score_science.isnot(None)
    ).all()

    scores = [r[0] for r in results]

    # 按分数段统计
    ranges = ['350-400', '400-450', '450-500', '500-550', '550-600', '600-650', '650-700', '700+']
    counts = [0] * 8
    for s in scores:
        if s < 400: counts[0] += 1
        elif s < 450: counts[1] += 1
        elif s < 500: counts[2] += 1
        elif s < 550: counts[3] += 1
        elif s < 600: counts[4] += 1
        elif s < 650: counts[5] += 1
        elif s < 700: counts[6] += 1
        else: counts[7] += 1

    return jsonify({'ranges': ranges, 'counts': counts})


@api_bp.route('/year_comparison')
def year_comparison():
    """年度热度对比 (按分数)"""
    results = db.session.query(
        AdmissionScore.year,
        func.avg(AdmissionScore.score_min).label('avg_heat'),
        func.max(AdmissionScore.score_min).label('max_heat'),
        func.min(AdmissionScore.score_min).label('min_heat'),
    ).group_by(AdmissionScore.year).order_by(AdmissionScore.year).all()

    return jsonify({
        'years': [r[0] for r in results],
        'avg_heat': [round(r[1], 1) if r[1] else 0 for r in results],
        'max_heat': [round(r[2], 1) if r[2] else 0 for r in results],
        'min_heat': [round(r[3], 1) if r[3] else 0 for r in results],
    })



@api_bp.route('/heat_trend_multi')
def heat_trend_multi():
    """多专业热度趋势对比"""
    ids = request.args.get('ids', '')
    if not ids:
        return jsonify({'error': 'missing ids'}), 400

    major_ids = [int(x) for x in ids.split(',') if x.isdigit()][:5]

    data = {}
    years_set = set()
    for mid in major_ids:
        major = Major.query.get(mid)
        if not major:
            continue
        pops = Popularity.query.filter_by(major_id=mid).order_by(Popularity.year).all()
        data[major.name] = {p.year: p.heat_score for p in pops}
        years_set.update(p.year for p in pops)

    years = sorted(years_set)
    series = []
    for name, year_data in data.items():
        series.append({
            'name': name,
            'values': [year_data.get(y, 0) for y in years],
        })

    return jsonify({'years': years, 'series': series})
