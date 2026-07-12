import os
import sys
from flask import Flask, request, jsonify, render_template
from database import db, PredictionRecord
from model import predict

# 创建 Flask 应用
app = Flask(__name__, instance_relative_config=True)

# Ensure instance folder exists
instance_path = app.instance_path
if not os.path.exists(instance_path):
    os.makedirs(instance_path, exist_ok=True)

# 配置数据库（SQLite，使用绝对路径）
db_path = os.path.join(instance_path, 'qingsuan.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
db.init_app(app)

# 创建数据表（首次运行自动创建）
with app.app_context():
    try:
        db.create_all()
        print('✅ 数据库已准备就绪')
    except Exception as e:
        print(f'❌ 数据库初始化失败: {e}', file=sys.stderr)
        sys.exit(1)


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
    try:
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
    except Exception as e:
        db.session.rollback()
        print(f'❌ 数据库保存失败: {e}', file=sys.stderr)
        return jsonify({'error': '数据保存失败'}), 500
    
    # 4. 返回结果给前端
    return jsonify(result)


# ========== 查看所有历史记录（管理员功能） ==========
@app.route('/records')
def show_records():
    records = PredictionRecord.query.order_by(PredictionRecord.created_at.desc()).all()
    return render_template('records.html', records=records)


# ========== 健康检查 ==========
@app.route('/health')
def health():
    return jsonify({'status': 'healthy'}), 200


# ========== 启动服务 ==========
if __name__ == '__main__':
    print('🚀 青贮AI服务已启动！')
    port = int(os.environ.get('PORT', 5000))
    print(f'📍 服务地址: http://0.0.0.0:{port}')
    print(f'📊 数据库路径: {db_path}')
    app.run(debug=False, host='0.0.0.0', port=port, threaded=True)

