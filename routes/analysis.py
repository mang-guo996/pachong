"""
数据分析路由
"""
from flask import Blueprint, render_template

analysis_bp = Blueprint('analysis', __name__)


@analysis_bp.route('/analysis')
def analysis():
    """数据分析仪表盘页"""
    return render_template('analysis.html')
