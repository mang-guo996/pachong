import time
from playwright.sync_api import sync_playwright

class PlaywrightCrawler:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def start(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=True)
        self.context = self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
        self.page = self.context.new_page()

    def select_year(self, year):
        try:
            # 检查是否有登录弹窗，如果有则尝试移除
            try:
                if self.page.locator("div[class*='login-popup_content']").is_visible():
                    print("  [弹窗] 发现登录弹窗，尝试移除...")
                    self.page.evaluate("document.querySelectorAll(\"div[class*='login-popup_content']\").forEach(el => el.style.display = 'none')")
                    self.page.evaluate("document.querySelectorAll(\"div[class*='ant-modal-mask']\").forEach(el => el.style.display = 'none')")
                    self.page.wait_for_timeout(1000)
            except:
                pass

            # 找到所有的 dropdown
            dropdowns = self.page.locator("div.ant-select-selection").all()
            if len(dropdowns) >= 2:
                # 点击第二个 dropdown (按学校分数线的年份)
                dropdowns[1].click()
                self.page.wait_for_timeout(1000)
                
                # 找到对应的年份选项
                options = self.page.locator("li.ant-select-dropdown-menu-item").all()
                for opt in options:
                    if year in opt.inner_text():
                        opt.click()
                        print(f"  [切换] 成功切换到 {year} 年")
                        self.page.wait_for_timeout(3000) # 等待表格更新
                        return True
            print(f"  [警告] 未找到 {year} 年份选项")
            return False
        except Exception as e:
            try:
                print(f"  [错误] 切换年份失败: {str(e)[:100]}")
            except:
                print("  [错误] 切换年份失败 (发生编码错误)")
            return False


    def select_province(self, province_name):
        try:
            # 找到省份下拉框 (通常是第一个 ant-select-selection--single)
            dropdown = self.page.locator(".ant-select-selection--single").first
            if dropdown.is_visible():
                dropdown.click()
                self.page.wait_for_timeout(1500)
                
                # 使用 XPath 或 text 查找省份选项
                option = self.page.locator(f"//div[text()='{province_name}']").first
                if option.is_visible():
                    option.click()
                    print(f"  [切换] 成功切换到 {province_name} 省")
                    self.page.wait_for_timeout(3000) # 等待表格更新
                    return True
                    
            print(f"  [警告] 未找到 {province_name} 省份选项或下拉框不可见")
            return False
        except Exception as e:
            print(f"  [错误] 切换省份失败: {e}")
            return False




    def crawl_school_scores(self, school_id):
        url = f"https://www.gaokao.cn/school/{school_id}/provinceline"
        print(f"正在访问: {url}")
        
        self.page.goto(url)
        # 等待数据加载
        self.page.wait_for_timeout(5000)
        
        # 尝试切换到陕西省，确保数据格式一致
        self.select_province("陕西")
        
        results = []

        major_results = []
        
        for target_year in ["2025", "2024", "2023"]:
            print(f"尝试获取 {target_year} 年数据...")
            if target_year != "2025": # 假设 2025 是默认的
                success = self.select_year(target_year)
                if not success:
                    continue
            
            # 获取所有表格行
            rows = self.page.locator("tr").all()
            print(f"  找到 {len(rows)} 行数据")
            
            for row in rows:
                text = row.inner_text().strip()
                # 过滤表头
                if "年份" in text and "批次" in text:
                    continue
                
                parts = text.split("\t")
                
                # 解析高校分数线 (通常以年份开头)
                if len(parts) >= 4 and parts[0].strip() == target_year:
                    year = parts[0].strip()
                    batch = parts[1].strip()
                    category = parts[2].strip()
                    score_rank = parts[3].strip()
                    
                    score = 0
                    rank = 0
                    if "/" in score_rank:
                        score_parts = score_rank.split("/")
                        if score_parts[0].strip().isdigit():
                            score = int(score_parts[0].strip())
                        if len(score_parts) > 1 and score_parts[1].strip().isdigit():
                            rank = int(score_parts[1].strip())
                    else:
                        # 尝试直接提取数字
                        import re
                        digits = re.findall(r'\d+', score_rank)
                        if digits:
                            score = int(digits[0])

                    
                    results.append({
                        "type": "school",
                        "year": year,
                        "batch": batch,
                        "category": category,
                        "score": score,
                        "rank": rank
                    })
                    print(f"    [提取高校] {year} | {batch} | {category} | 分数: {score}")
                
                # 解析专业分数线 (通常不以年份开头，第一列是专业名，第二列是分数/位次)
                elif len(parts) >= 2 and not parts[0].strip().isdigit() and "/" in parts[1]:
                    major_name = parts[0].strip()
                    score_rank = parts[1].strip()
                    
                    if "专业名称" in major_name or "录取率" in major_name:
                        continue
                        
                    score = 0
                    rank = 0
                    if "/" in score_rank:
                        score_parts = score_rank.split("/")
                        if score_parts[0].strip().isdigit():
                            score = int(score_parts[0].strip())
                        if len(score_parts) > 1 and score_parts[1].strip().isdigit():
                            rank = int(score_parts[1].strip())
                    else:
                        # 尝试直接提取数字
                        import re
                        digits = re.findall(r'\d+', score_rank)
                        if digits:
                            score = int(digits[0])

                            
                    major_results.append({
                        "type": "major",
                        "year": target_year,
                        "major_name": major_name,
                        "score": score,
                        "rank": rank
                    })
                    print(f"    [提取专业] {target_year} | {major_name} | 分数: {score}")
                
        return {"school_scores": results, "major_scores": major_results}



    def close(self):
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

if __name__ == "__main__":
    crawler = PlaywrightCrawler()
    crawler.start()
    try:
        data = crawler.crawl_school_scores("140")
        print(f"共获取到 {len(data)} 条有效数据")
    finally:
        crawler.close()
