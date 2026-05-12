"""
使用 Playwright 抓取真实数据并存入数据库 (DOM 解析版)
"""
import time
from app import create_app
from models.models import db, University, Major, AdmissionScore, Popularity
from crawler.playwright_crawler import PlaywrightCrawler

def run():
    app = create_app()

    with app.app_context():
        print("=" * 50)
        print("开始抓取真实数据 (Playwright DOM 模式)")
        print("=" * 50)

        # 初始化爬虫
        crawler = PlaywrightCrawler()
        crawler.start()

        try:
            # 1. 定义要抓取的高校 (前20所)
            schools = [
                {"id": "140", "name": "清华大学"},
                {"id": "31", "name": "北京大学"},
                # {"id": "114", "name": "浙江大学"},
                # {"id": "125", "name": "上海交通大学"},
                # {"id": "132", "name": "复旦大学"},
                # {"id": "111", "name": "南京大学"},
                # {"id": "66", "name": "中国科学技术大学"},
                # {"id": "42", "name": "武汉大学"},
                # {"id": "127", "name": "华中科技大学"},
                # {"id": "330", "name": "西安交通大学"},
                # {"id": "47", "name": "哈尔滨工业大学"},
                # {"id": "104", "name": "中山大学"},
                # {"id": "143", "name": "北京航空航天大学"},
                # {"id": "573", "name": "北京协和医学院"},
                # {"id": "34", "name": "东南大学"},
                # {"id": "99", "name": "四川大学"},
                # {"id": "109", "name": "山东大学"},
                # {"id": "46", "name": "中国人民大学"},
                # {"id": "73", "name": "同济大学"},
                # {"id": "52", "name": "北京师范大学"}
            ]

            
            for school in schools:
                school_id = school["id"]
                school_name = school["name"]
                
                print(f"\n开始处理: {school_name}")
                
                # 检查高校是否存在
                uni = University.query.filter_by(name=school_name).first()
                if not uni:
                    uni = University(
                        name=school_name,
                        province="北京",
                        city="北京",
                        type="综合",
                        level="本科",
                        is_985=True,
                        is_211=True,
                        is_double_first_class=True,
                        ranking=1
                    )
                    db.session.add(uni)
                    db.session.flush()
                
                # 抓取数据
                crawled_data = crawler.crawl_school_scores(school_id)
                school_records = crawled_data["school_scores"]
                major_records = crawled_data["major_scores"]
                
                print(f"提取到 {len(school_records)} 条高校分数数据，{len(major_records)} 条专业分数数据")
                
                # 保存高校分数
                for record in school_records:
                    year = record["year"]
                    batch = record["batch"]
                    category = record["category"]
                    score = record["score"]
                    
                    if score > 0:
                        # 检查是否已存在
                        existing = AdmissionScore.query.filter_by(
                            university_id=uni.id,
                            year=int(year) if year.isdigit() else 2025,
                            province="陕西",
                            batch=batch
                        ).first()
                        
                        if not existing:
                            # 找一个默认专业关联 (高校总分线)
                            default_major = Major.query.filter_by(name="高校总分线").first()
                            if not default_major:
                                default_major = Major(name="高校总分线", code="0000", category="通用", discipline="通用")
                                db.session.add(default_major)
                                db.session.flush()
                                
                            s = AdmissionScore(
                                university_id=uni.id,
                                major_id=default_major.id,
                                year=int(year) if year.isdigit() else 2025,
                                province="陕西",
                                batch=batch,
                                score_min=score,
                                score_science=score,
                                enrollment=10
                            )

                            db.session.add(s)
                            print(f"  [保存高校] {year} {batch}: {score}分")
                
                # 保存专业分数
                for record in major_records:
                    year = record["year"]
                    major_name = record["major_name"]
                    score = record["score"]
                    
                    if score > 0:
                        # 查找或创建专业
                        mj = Major.query.filter_by(name=major_name).first()
                        if not mj:
                            mj = Major(name=major_name, code="9999", category="抓取专业", discipline="抓取学科")
                            db.session.add(mj)
                            db.session.flush()
                            
                        # 检查是否已存在分数
                        existing = AdmissionScore.query.filter_by(
                            university_id=uni.id,
                            major_id=mj.id,
                            year=int(year) if year.isdigit() else 2025,
                            province="陕西"
                        ).first()
                        
                        if not existing:
                            s = AdmissionScore(
                                university_id=uni.id,
                                major_id=mj.id,
                                year=int(year) if year.isdigit() else 2025,
                                province="陕西",
                                batch="普通类一段", # 假设专业都是普通类一段
                                score_min=score,
                                score_science=score,
                                enrollment=10
                            )

                            db.session.add(s)
                            print(f"  [保存专业] {year} {major_name}: {score}分")
                
                db.session.commit()

                
        finally:
            crawler.close()
            
        print("=" * 50)
        print("数据抓取与处理完成！")
        print("=" * 50)

if __name__ == '__main__':
    run()
