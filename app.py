from flask import Flask, request, render_template_string
import sqlite3
import os

app = Flask(__name__)

# 获取数据库文件路径
db_path = os.path.join(os.path.dirname(__file__), '劳动力调查编码.db')

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=yes">
    <title>劳动力调查编码辅助工具</title>
    <style>
        * {
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background: #f0f2f5;
            margin: 0;
            padding: 20px;
        }
        .container {
            max-width: 600px;
            margin: 0 auto;
        }
        h1 {
            font-size: 22px;
            color: #1a73e8;
            text-align: center;
            margin-bottom: 20px;
        }
        .search-box {
            background: white;
            border-radius: 12px;
            padding: 16px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        input {
            width: 100%;
            padding: 14px 16px;
            font-size: 16px;
            border: 1px solid #ddd;
            border-radius: 8px;
            outline: none;
            box-sizing: border-box;
        }
        input:focus {
            border-color: #1a73e8;
        }
        button {
            width: 100%;
            margin-top: 12px;
            padding: 12px;
            font-size: 16px;
            background-color: #1a73e8;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
        }
        button:hover {
            background-color: #1557b0;
        }
        .result {
            background: white;
            border-radius: 12px;
            padding: 16px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .section {
            margin-bottom: 20px;
        }
        .section-title {
            font-size: 18px;
            font-weight: bold;
            color: #1a73e8;
            border-left: 4px solid #1a73e8;
            padding-left: 12px;
            margin-bottom: 12px;
        }
        .item {
            padding: 10px 12px;
            background: #f8f9fa;
            border-radius: 8px;
            margin-bottom: 8px;
        }
        .code {
            font-family: monospace;
            font-size: 13px;
            color: #666;
        }
        .name {
            font-size: 16px;
            font-weight: 500;
            margin-top: 4px;
        }
        .empty {
            color: #999;
            text-align: center;
            padding: 20px;
        }
        .tip {
            font-size: 12px;
            color: #999;
            text-align: center;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 劳动力调查编码辅助工具</h1>
        <div class="search-box">
            <form method="POST">
                <input type="text" name="keyword" placeholder="请输入F18_2或F19描述，例如：种玉米、养猪、开出租..." value="{{ keyword }}" autocomplete="off">
                <button type="submit">🔎 搜索推荐</button>
            </form>
        </div>
        {% if keyword %}
        <div class="result">
            <div class="section">
                <div class="section-title">📋 行业推荐（4位码）</div>
                {% if industries %}
                    {% for code, name in industries %}
                    <div class="item">
                        <div class="code">{{ code }}</div>
                        <div class="name">{{ name }}</div>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="empty">未找到匹配的行业，请尝试更通用的描述</div>
                {% endif %}
            </div>
            <div class="section">
                <div class="section-title">👔 职业推荐（5位码）</div>
                {% if occupations %}
                    {% for code, name in occupations %}
                    <div class="item">
                        <div class="code">{{ code }}</div>
                        <div class="name">{{ name }}</div>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="empty">未找到匹配的职业，请尝试更通用的描述</div>
                {% endif %}
            </div>
        </div>
        <div class="tip">
            💡 提示：可以输入关键词如「玉米」「养猪」「医生」「会计」等
        </div>
        {% endif %}
    </div>
</body>
</html>
'''

def search_industry(keyword):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT code4, name FROM industry_code 
        WHERE keyword LIKE ? OR name LIKE ? 
        LIMIT 5
    """, (f'%{keyword}%', f'%{keyword}%'))
    results = cursor.fetchall()
    conn.close()
    return results

def search_occupation(keyword):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT code5, name FROM occupation_code 
        WHERE keyword LIKE ? OR name LIKE ? 
        LIMIT 5
    """, (f'%{keyword}%', f'%{keyword}%'))
    results = cursor.fetchall()
    conn.close()
    return results

@app.route('/', methods=['GET', 'POST'])
def index():
    keyword = ''
    industries = []
    occupations = []
    if request.method == 'POST':
        keyword = request.form.get('keyword', '').strip()
        if keyword:
            industries = search_industry(keyword)
            occupations = search_occupation(keyword)
    return render_template_string(HTML_TEMPLATE, keyword=keyword, industries=industries, occupations=occupations)

if __name__ == '__main__':
    print("=" * 50)
    print("✅ 搜索服务已启动！")
    print("📱 在手机上打开浏览器，访问以下地址：")
    print("=" * 50)
    import socket
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    print(f"   http://{local_ip}:5000")
    print("=" * 50)
    print("⚠️  请确保手机和电脑连接同一个WiFi")
    print("⚠️  关闭程序请按 Ctrl+C")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=False)