# 基于爬虫的高校专业报考热度的设计与实现

> Python 爬虫 + Flask + ECharts 数据可视化分析系统

---

## 环境要求

- Python 3.8+
- pip 包管理器

---

## 快速启动

### 1. 创建虚拟环境

```bash
# 进入项目目录
cd d:\-\pachong

# 创建虚拟环境
python -m venv venv
```

### 2. 激活虚拟环境

**Windows (PowerShell)：**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (CMD)：**
```cmd
.\venv\Scripts\activate.bat
```

> ⚠️ 如果 PowerShell 提示"无法加载文件，因为在此系统上禁止运行脚本"，请先执行：
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 运行爬虫获取真实数据

```bash
# 运行爬虫（需要联网，会自动打开浏览器或在后台运行）
python run_crawler.py
```

爬虫会获取配置的 20 所高校的真实录取分数线并存入数据库。

### 5. 启动项目

```bash
python app.py
```

### 6. 访问系统

浏览器打开：**http://127.0.0.1:5000**

---

## 项目结构

```
pachong/
├── app.py                  # Flask 应用主入口
├── config.py               # 配置文件
├── init_db.py              # 数据库初始化脚本（仅建表）
├── run_crawler.py          # 爬虫运行脚本（获取真实数据）
├── requirements.txt        # 依赖列表
├── README.md               # 本文档
├── crawler/                # 爬虫模块
│   └── playwright_crawler.py # Playwright 爬虫实现
├── models/
│   └── models.py           # 数据库模型
├── routes/                 # 路由
│   ├── main.py             # 主页路由
│   ├── analysis.py         # 分析页路由
│   └── api.py              # API 接口
├── templates/              # HTML 模板
│   ├── base.html
│   ├── index.html
│   ├── majors.html
│   ├── major_detail.html
│   ├── universities.html
│   ├── analysis.html
│   └── search.html
├── static/                 # 静态资源
│   ├── css/style.css
│   └── js/charts.js
└── data/                   # 数据库文件目录
    └── app.db
```


---

## 功能页面

| 页面 | 路径 | 说明 |
|:---|:---|:---|
| 首页仪表盘 | `/` | 统计概览 + 热门专业 TOP10 |
| 专业库 | `/majors` | 专业列表，支持按学科/类别筛选 |
| 专业详情 | `/major/<id>` | 热度趋势、录取分数详情 |
| 高校库 | `/universities` | 高校列表，支持 985/211 筛选 |
| 数据分析 | `/analysis` | 多维度可视化图表 |
| 搜索 | `/search?q=关键词` | 专业和高校搜索 |

---

## 技术栈

| 模块 | 技术 |
|:---|:---|
| 后端 | Flask + Flask-SQLAlchemy |
| 数据库 | SQLite |
| 爬虫 | requests + BeautifulSoup4 |
| 可视化 | ECharts 5.x |
| 前端 | HTML + CSS（深色主题） |
| 数据处理 | pandas |

---

## 常用命令

```bash
# 激活虚拟环境
.\venv\Scripts\Activate.ps1

# 重新初始化数据库（清空后重新生成数据）
del data\app.db
python init_db.py

# 启动开发服务器
python app.py

# 退出虚拟环境
deactivate
```
