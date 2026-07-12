from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# 创建数据库对象
db = SQLAlchemy()

# 定义"测算记录"数据表
class PredictionRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)          # 自动编号
    temp = db.Column(db.Float, nullable=False)            # 窖温
    ph = db.Column(db.Float, nullable=False)              # pH值
    straw_type = db.Column(db.String(20), nullable=False) # 秸秆品类
    moisture = db.Column(db.Float, nullable=False)        # 含水率
    degradation = db.Column(db.String(20))                # 降解率结果
    risk_level = db.Column(db.String(10))                 # 风险等级
    dosage = db.Column(db.String(20))                     # 菌剂配比
    trend = db.Column(db.String(20))                      # 发酵趋势
    created_at = db.Column(db.DateTime, default=datetime.now)  # 记录时间

    def __repr__(self):
        return f'<Record {self.id} - {self.created_at}>'