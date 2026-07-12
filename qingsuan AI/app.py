from flask import Flask, request, jsonify, render_template
from database import db, PredictionRecord
from model import predict

# 创建 Flask 应用
app = Flask(__name__)

# 配置数据库（SQLite，轻量级，无需额外安装）
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///qingsuan.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
db.init_app(app)

# 创建数据表（首次运行自动创建）
with app.app_context():
    db.create_all()
    print('✅ 数据库已准备就绪')


# ========== 首页 ==========
@app.route('/')
def index():
    return render_template('index.html')


# ========== AI测算API ==========
@app.route('/api/predict', methods=['POST'])
def do_predict():
    # 1. 接收前端传来的数据
    data = request.get_json()
    temp = data.get('temp')
    ph = data.get('ph')
    straw_type = data.get('straw_type')
    moisture = data.get('moisture')
    
    # 2. 调用模型计算
    result = predict(temp, ph, straw_type, moisture)
    
    # 3. 存入数据库
    record = PredictionRecord(
        temp=temp,
        ph=ph,
        straw_type=straw_type,
        moisture=moisture,
        degradation=result['degradation'],
        risk_level=result['risk_level'],
        dosage=result['dosage'],
        trend=result['trend']
    )
    db.session.add(record)
    db.session.commit()
    
    # 4. 返回结果给前端
    return jsonify(result)


# ========== 查看所有历史记录（管理员功能） ==========
@app.route('/records')
def show_records():
    records = PredictionRecord.query.order_by(PredictionRecord.created_at.desc()).all()
    return render_template('records.html', records=records)


# ========== 启动服务 ==========
if __name__ == '__main__':
    print('🚀 青贮AI服务已启动！')
    print('📍 访问地址: http://127.0.0.1:5000')
    print('📱 手机访问: 将127.0.0.1换成你的局域网IP')
    app.run(debug=True, host='0.0.0.0', port=5000)