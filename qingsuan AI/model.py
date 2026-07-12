def predict(temp, ph, straw_type, moisture):
    """
    青贮AI预测模型
    输入：窖温、pH、秸秆品类、含水率
    输出：降解率、风险等级、菌剂配比、发酵趋势
    """
    
    # ========== 1. 计算纤维降解率 ==========
    # 温度因子：-5℃~15℃ 映射到 0.4~1.0
    temp_factor = max(0.4, min(1.0, (temp + 5) / 20))
    
    # pH因子：4.2 最佳
    ph_factor = 1.0 - 0.2 * min(1, abs(ph - 4.2) / 1.2)
    ph_factor = max(0.5, min(1.0, ph_factor))
    
    # 含水率因子：65% 最佳
    moisture_factor = 1.0 - 0.3 * min(1, abs(moisture - 65) / 15)
    moisture_factor = max(0.5, min(1.0, moisture_factor))
    
    # 秸秆品类系数
    straw_map = {'玉米': 1.0, '小麦': 0.88, '水稻': 0.82, '高粱': 0.92, '其他': 0.78}
    straw_factor = straw_map.get(straw_type, 0.85)
    
    # 基础降解率
    base_deg = 62 + (temp_factor * 12) + (ph_factor * 6) + (moisture_factor * 5) + (straw_factor * 4)
    
    # 低温驯化补偿
    cold_comp = 0
    if temp < 2:
        cold_comp = 5
    elif temp < 6:
        cold_comp = 3
    
    degradation = round(min(88, max(45, base_deg + cold_comp)), 1)
    
    # ========== 2. 计算霉变风险 ==========
    risk_score = 0
    if temp > 12: risk_score += 1.2
    if temp < 0: risk_score += 0.8
    if ph > 5.0: risk_score += 1.5
    if ph < 3.8: risk_score += 0.5
    if moisture > 75: risk_score += 1.8
    if moisture < 50: risk_score += 0.6
    if straw_type == '水稻': risk_score += 0.7
    if straw_type == '小麦': risk_score += 0.5
    
    if risk_score > 3.0:
        risk_level = '高'
    elif risk_score > 1.8:
        risk_level = '中'
    else:
        risk_level = '低'
    
    # ========== 3. 计算菌剂配比 ==========
    base_dosage = 120 + (70 - degradation) * 1.2
    if risk_level == '高':
        base_dosage += 40
    elif risk_level == '中':
        base_dosage += 18
    dosage = round(min(280, max(80, base_dosage)))
    
    # ========== 4. 判断72h发酵趋势 ==========
    if degradation > 72 and risk_level != '高':
        trend = '快速上升'
        trend_desc = '发酵活跃，72h 降解率可达 75%+'
    elif degradation > 60 and risk_level != '高':
        trend = '平稳上升'
        trend_desc = '发酵正常，72h 降解率约 65%~72%'
    elif risk_level == '高':
        trend = '风险抑制'
        trend_desc = '霉变风险偏高，建议调整参数或增加菌剂'
    else:
        trend = '缓慢发酵'
        trend_desc = '低温环境下发酵偏慢，菌剂驯化可改善'
    
    # ========== 返回结果 ==========
    return {
        'degradation': f'{degradation}%',
        'risk_level': risk_level,
        'dosage': f'{dosage} g/t',
        'trend': trend,
        'trend_desc': trend_desc
    }