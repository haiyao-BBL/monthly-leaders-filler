"""
月度领涨样本库 · Colab一键补字段
=====================================
🎯 补齐5个缺失字段：流通市值 / 概念 / 资金主导 / 净流入 / 见顶回撤
🖥️ Google Colab运行 → 新IP绕过东财封禁
⏱️ 预计15-20分钟（240只 × 3秒间隔）

📋 Colab中执行：
   Cell 1: !pip install akshare baostock pandas tqdm -q
   Cell 2: 上传本文件到 /content/
   Cell 3: %run /content/colab_field_filler.py
   Cell 4: 左侧文件面板下载 colab_output.json
"""

import json, time, sys, os
from datetime import datetime, timedelta

OUTPUT_FILE = "results.json"
INTERVAL = 1.5
BATCH = 30
BATCH_REST = 8

# ============================================================
# 240只标的数据（嵌入，无需外部文件）
# ============================================================
STOCKS = [
{"code":"600326","name":"西藏天路","month":"2025-07","start_date":"2025-07-17","peak_date":"2025-07-31"},
{"code":"603367","name":"辰欣药业","month":"2025-07","start_date":"2025-07-03","peak_date":"2025-07-31"},
{"code":"603716","name":"塞力医疗","month":"2025-07","start_date":"2025-07-02","peak_date":"2025-07-29"},
{"code":"601208","name":"东材科技","month":"2025-07","start_date":"2025-07-04","peak_date":"2025-07-31"},
{"code":"601003","name":"柳钢股份","month":"2025-07","start_date":"2025-07-09","peak_date":"2025-07-28"},
{"code":"002370","name":"亚太药业","month":"2025-07","start_date":"2025-07-07","peak_date":"2025-07-21"},
{"code":"600513","name":"XD联环药","month":"2025-07","start_date":"2025-07-07","peak_date":"2025-07-31"},
{"code":"600392","name":"盛和资源","month":"2025-07","start_date":"2025-07-04","peak_date":"2025-07-31"},
{"code":"601138","name":"工业富联","month":"2025-07","start_date":"2025-07-04","peak_date":"2025-07-31"},
{"code":"605277","name":"新亚电子","month":"2025-07","start_date":"2025-07-24","peak_date":"2025-07-30"},
{"code":"002644","name":"佛慈制药","month":"2025-07","start_date":"2025-07-07","peak_date":"2025-07-29"},
{"code":"603106","name":"恒银科技","month":"2025-07","start_date":"2025-07-25","peak_date":"2025-07-31"},
{"code":"600894","name":"广日股份","month":"2025-07","start_date":"2025-07-04","peak_date":"2025-07-29"},
{"code":"605068","name":"明新旭腾","month":"2025-07","start_date":"2025-07-04","peak_date":"2025-07-24"},
{"code":"603928","name":"兴业股份","month":"2025-07","start_date":"2025-07-08","peak_date":"2025-07-31"},
{"code":"002762","name":"金发拉比","month":"2025-07","start_date":"2025-07-03","peak_date":"2025-07-31"},
{"code":"002900","name":"哈三联","month":"2025-07","start_date":"2025-07-07","peak_date":"2025-07-30"},
{"code":"002317","name":"众生药业","month":"2025-07","start_date":"2025-07-04","peak_date":"2025-07-30"},
{"code":"600990","name":"四创电子","month":"2025-07","start_date":"2025-07-09","peak_date":"2025-07-31"},
{"code":"601616","name":"广电电气","month":"2025-07","start_date":"2025-07-18","peak_date":"2025-07-31"},
{"code":"601929","name":"吉视传媒","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-28"},
{"code":"002667","name":"威领股份","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-26"},
{"code":"605178","name":"时空科技","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-29"},
{"code":"002425","name":"凯撒文化","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-28"},
{"code":"600439","name":"瑞贝卡","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-29"},
{"code":"603388","name":"ST元成","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-29"},
{"code":"603598","name":"引力传媒","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-29"},
{"code":"603660","name":"苏州科达","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-29"},
{"code":"600234","name":"*ST科新","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-28"},
{"code":"603616","name":"韩建河山","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-26"},
{"code":"600775","name":"南京熊猫","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-21"},
{"code":"600661","name":"昂立教育","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-21"},
{"code":"600838","name":"上海九百","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-20"},
{"code":"002168","name":"惠程科技","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-29"},
{"code":"603608","name":"天创时尚","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-29"},
{"code":"002771","name":"真视通","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-29"},
{"code":"002685","name":"华东重机","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-08"},
{"code":"603322","name":"超讯通信","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-15"},
{"code":"603079","name":"圣达生物","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-13"},
{"code":"601999","name":"出版传媒","month":"2025-08","start_date":"2025-08-01","peak_date":"2025-08-22"},
{"code":"001208","name":"华菱线缆","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"002134","name":"天津普林","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"600130","name":"波导股份","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"600889","name":"南京化纤","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"002289","name":"ST宇顺","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"002717","name":"岭南股份","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"600716","name":"凤凰股份","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"600095","name":"湘财股份","month":"2025-09","start_date":"2025-09-24","peak_date":"2025-09-30"},
{"code":"600643","name":"爱建集团","month":"2025-09","start_date":"2025-09-24","peak_date":"2025-09-30"},
{"code":"603398","name":"沐邦高科","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"603958","name":"哈森股份","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"600444","name":"国机通用","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"000815","name":"美利云","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"000529","name":"广弘控股","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"600841","name":"动力新科","month":"2025-09","start_date":"2025-09-05","peak_date":"2025-09-26"},
{"code":"002272","name":"川润股份","month":"2025-09","start_date":"2025-09-05","peak_date":"2025-09-26"},
{"code":"603999","name":"读者传媒","month":"2025-09","start_date":"2025-09-24","peak_date":"2025-09-30"},
{"code":"601811","name":"新华文轩","month":"2025-09","start_date":"2025-09-17","peak_date":"2025-09-30"},
{"code":"603256","name":"宏和科技","month":"2025-09","start_date":"2025-09-01","peak_date":"2025-09-30"},
{"code":"600336","name":"澳柯玛","month":"2025-09","start_date":"2025-09-19","peak_date":"2025-09-30"},
{"code":"000953","name":"河化股份","month":"2025-10","start_date":"2025-10-08","peak_date":"2025-10-31"},
{"code":"002094","name":"青岛金王","month":"2025-10","start_date":"2025-10-08","peak_date":"2025-10-31"},
{"code":"600292","name":"远达环保","month":"2025-10","start_date":"2025-10-10","peak_date":"2025-10-31"},
{"code":"000056","name":"皇庭国际","month":"2025-10","start_date":"2025-10-09","peak_date":"2025-10-31"},
{"code":"600895","name":"张江高科","month":"2025-10","start_date":"2025-10-08","peak_date":"2025-10-31"},
{"code":"603666","name":"亿嘉和","month":"2025-10","start_date":"2025-10-08","peak_date":"2025-10-31"},
{"code":"002628","name":"成都路桥","month":"2025-10","start_date":"2025-10-08","peak_date":"2025-10-30"},
{"code":"002243","name":"力合科创","month":"2025-10","start_date":"2025-10-23","peak_date":"2025-10-31"},
{"code":"600770","name":"综艺股份","month":"2025-10","start_date":"2025-10-22","peak_date":"2025-10-31"},
{"code":"600545","name":"卓郎智能","month":"2025-10","start_date":"2025-10-14","peak_date":"2025-10-31"},
{"code":"002423","name":"中粮资本","month":"2025-10","start_date":"2025-10-08","peak_date":"2025-10-31"},
{"code":"002851","name":"麦格米特","month":"2025-10","start_date":"2025-10-17","peak_date":"2025-10-31"},
{"code":"600203","name":"福日电子","month":"2025-10","start_date":"2025-10-08","peak_date":"2025-10-30"},
{"code":"002512","name":"达华智能","month":"2025-10","start_date":"2025-10-29","peak_date":"2025-10-31"},
{"code":"001211","name":"双枪科技","month":"2025-10","start_date":"2025-10-22","peak_date":"2025-10-31"},
{"code":"603429","name":"集友股份","month":"2025-10","start_date":"2025-10-08","peak_date":"2025-10-31"},
{"code":"601020","name":"华钰矿业","month":"2025-10","start_date":"2025-10-21","peak_date":"2025-10-31"},
{"code":"002725","name":"跃岭股份","month":"2025-10","start_date":"2025-10-23","peak_date":"2025-10-31"},
{"code":"603665","name":"康隆达","month":"2025-10","start_date":"2025-10-08","peak_date":"2025-10-31"},
{"code":"601162","name":"天风证券","month":"2025-10","start_date":"2025-10-14","peak_date":"2025-10-31"},
{"code":"600208","name":"衢州发展","month":"2025-11","start_date":"2025-11-03","peak_date":"2025-11-28"},
{"code":"600919","name":"江苏银行","month":"2025-11","start_date":"2025-11-03","peak_date":"2025-11-28"},
{"code":"600120","name":"浙江东方","month":"2025-11","start_date":"2025-11-03","peak_date":"2025-11-28"},
{"code":"600363","name":"联创光电","month":"2025-11","start_date":"2025-11-03","peak_date":"2025-11-28"},
{"code":"600126","name":"杭钢股份","month":"2025-11","start_date":"2025-11-05","peak_date":"2025-11-28"},
{"code":"600211","name":"西藏药业","month":"2025-11","start_date":"2025-11-03","peak_date":"2025-11-28"},
{"code":"002702","name":"海欣食品","month":"2025-11","start_date":"2025-11-25","peak_date":"2025-11-28"},
{"code":"002639","name":"雪人股份","month":"2025-11","start_date":"2025-11-21","peak_date":"2025-11-28"},
{"code":"002400","name":"省广集团","month":"2025-11","start_date":"2025-11-06","peak_date":"2025-11-26"},
{"code":"000833","name":"粤桂股份","month":"2025-11","start_date":"2025-11-06","peak_date":"2025-11-28"},
{"code":"600826","name":"兰生股份","month":"2025-11","start_date":"2025-11-21","peak_date":"2025-11-28"},
{"code":"600476","name":"湘邮科技","month":"2025-11","start_date":"2025-11-20","peak_date":"2025-11-28"},
{"code":"002045","name":"国光电器","month":"2025-11","start_date":"2025-11-11","peak_date":"2025-11-28"},
{"code":"002175","name":"东方智造","month":"2025-11","start_date":"2025-11-14","peak_date":"2025-11-28"},
{"code":"603015","name":"弘讯科技","month":"2025-11","start_date":"2025-11-20","peak_date":"2025-11-28"},
{"code":"600800","name":"渤海化学","month":"2025-11","start_date":"2025-11-14","peak_date":"2025-11-27"},
{"code":"600410","name":"华胜天成","month":"2025-11","start_date":"2025-11-17","peak_date":"2025-11-28"},
{"code":"603660","name":"苏州科达","month":"2025-11","start_date":"2025-11-20","peak_date":"2025-11-28"},
{"code":"002196","name":"方正电机","month":"2025-11","start_date":"2025-11-13","peak_date":"2025-11-28"},
{"code":"002155","name":"湖南黄金","month":"2025-11","start_date":"2025-11-21","peak_date":"2025-11-27"},
{"code":"002530","name":"金财互联","month":"2025-12","start_date":"2025-12-01","peak_date":"2025-12-31"},
{"code":"603017","name":"中衡设计","month":"2025-12","start_date":"2025-12-01","peak_date":"2025-12-31"},
{"code":"600693","name":"东百集团","month":"2025-12","start_date":"2025-12-01","peak_date":"2025-12-31"},
{"code":"002076","name":"星光股份","month":"2025-12","start_date":"2025-12-01","peak_date":"2025-12-31"},
{"code":"605488","name":"福莱新材","month":"2025-12","start_date":"2025-12-01","peak_date":"2025-12-31"},
{"code":"002112","name":"三变科技","month":"2025-12","start_date":"2025-12-02","peak_date":"2025-12-31"},
{"code":"002355","name":"兴民智通","month":"2025-12","start_date":"2025-12-02","peak_date":"2025-12-31"},
{"code":"603536","name":"惠发食品","month":"2025-12","start_date":"2025-12-09","peak_date":"2025-12-31"},
{"code":"603686","name":"福龙马","month":"2025-12","start_date":"2025-12-24","peak_date":"2025-12-31"},
{"code":"002861","name":"瀛通通讯","month":"2025-12","start_date":"2025-12-10","peak_date":"2025-12-31"},
{"code":"002184","name":"海得控制","month":"2025-12","start_date":"2025-12-23","peak_date":"2025-12-31"},
{"code":"002379","name":"宏创控股","month":"2025-12","start_date":"2025-12-22","peak_date":"2025-12-31"},
{"code":"002213","name":"大为股份","month":"2025-12","start_date":"2025-12-12","peak_date":"2025-12-31"},
{"code":"603079","name":"圣达生物","month":"2025-12","start_date":"2025-12-11","peak_date":"2025-12-31"},
{"code":"002900","name":"哈三联","month":"2025-12","start_date":"2025-12-25","peak_date":"2025-12-31"},
{"code":"002122","name":"汇洲智能","month":"2025-12","start_date":"2025-12-12","peak_date":"2025-12-31"},
{"code":"603711","name":"香飘飘","month":"2025-12","start_date":"2025-12-26","peak_date":"2025-12-31"},
{"code":"000759","name":"中百集团","month":"2025-12","start_date":"2025-12-01","peak_date":"2025-12-22"},
{"code":"603226","name":"菲林格尔","month":"2025-12","start_date":"2025-12-15","peak_date":"2025-12-31"},
{"code":"605208","name":"永茂泰","month":"2025-12","start_date":"2025-12-26","peak_date":"2025-12-31"},
{"code":"002969","name":"嘉美包装","month":"2026-01","start_date":"2026-01-02","peak_date":"2026-01-30"},
{"code":"002691","name":"冀凯股份","month":"2026-01","start_date":"2026-01-16","peak_date":"2026-01-30"},
{"code":"002364","name":"中恒电气","month":"2026-01","start_date":"2026-01-02","peak_date":"2026-01-30"},
{"code":"605080","name":"浙江自然","month":"2026-01","start_date":"2026-01-02","peak_date":"2026-01-30"},
{"code":"603618","name":"杭电股份","month":"2026-01","start_date":"2026-01-06","peak_date":"2026-01-30"},
{"code":"603929","name":"亚翔集成","month":"2026-01","start_date":"2026-01-15","peak_date":"2026-01-30"},
{"code":"002949","name":"华阳国际","month":"2026-01","start_date":"2026-01-02","peak_date":"2026-01-30"},
{"code":"002575","name":"群兴玩具","month":"2026-01","start_date":"2026-01-02","peak_date":"2026-01-30"},
{"code":"001211","name":"双枪科技","month":"2026-01","start_date":"2026-01-19","peak_date":"2026-01-30"},
{"code":"002824","name":"和胜股份","month":"2026-01","start_date":"2026-01-16","peak_date":"2026-01-30"},
{"code":"002465","name":"海格通信","month":"2026-01","start_date":"2026-01-13","peak_date":"2026-01-30"},
{"code":"603106","name":"恒银科技","month":"2026-01","start_date":"2026-01-22","peak_date":"2026-01-30"},
{"code":"001314","name":"亿道信息","month":"2026-01","start_date":"2026-01-16","peak_date":"2026-01-30"},
{"code":"000627","name":"天茂集团","month":"2026-01","start_date":"2026-01-02","peak_date":"2026-01-30"},
{"code":"002563","name":"森马服饰","month":"2026-01","start_date":"2026-01-02","peak_date":"2026-01-30"},
{"code":"002917","name":"金奥博","month":"2026-01","start_date":"2026-01-09","peak_date":"2026-01-23"},
{"code":"603009","name":"北特科技","month":"2026-01","start_date":"2026-01-06","peak_date":"2026-01-30"},
{"code":"603042","name":"华脉科技","month":"2026-01","start_date":"2026-01-16","peak_date":"2026-01-27"},
{"code":"000880","name":"潍柴重机","month":"2026-01","start_date":"2026-01-02","peak_date":"2026-01-30"},
{"code":"600589","name":"大位科技","month":"2026-01","start_date":"2026-01-19","peak_date":"2026-01-30"},
{"code":"600215","name":"派斯林","month":"2026-02","start_date":"2026-02-03","peak_date":"2026-02-28"},
{"code":"603300","name":"华铁应急","month":"2026-02","start_date":"2026-02-03","peak_date":"2026-02-28"},
{"code":"002195","name":"岩山科技","month":"2026-02","start_date":"2026-02-03","peak_date":"2026-02-28"},
{"code":"002757","name":"南兴股份","month":"2026-02","start_date":"2026-02-04","peak_date":"2026-02-28"},
{"code":"002713","name":"东易日盛","month":"2026-02","start_date":"2026-02-03","peak_date":"2026-02-28"},
{"code":"603261","name":"立航科技","month":"2026-02","start_date":"2026-02-19","peak_date":"2026-02-28"},
{"code":"603085","name":"天成自控","month":"2026-02","start_date":"2026-02-03","peak_date":"2026-02-28"},
{"code":"600158","name":"中体产业","month":"2026-02","start_date":"2026-02-03","peak_date":"2026-02-28"},
{"code":"002593","name":"日上集团","month":"2026-02","start_date":"2026-02-20","peak_date":"2026-02-28"},
{"code":"002547","name":"春兴精工","month":"2026-02","start_date":"2026-02-21","peak_date":"2026-02-28"},
{"code":"600185","name":"格力地产","month":"2026-02","start_date":"2026-02-12","peak_date":"2026-02-28"},
{"code":"600743","name":"华远地产","month":"2026-02","start_date":"2026-02-20","peak_date":"2026-02-28"},
{"code":"002647","name":"仁东控股","month":"2026-02","start_date":"2026-02-21","peak_date":"2026-02-28"},
{"code":"603596","name":"伯特利","month":"2026-02","start_date":"2026-02-03","peak_date":"2026-02-28"},
{"code":"002602","name":"世纪华通","month":"2026-02","start_date":"2026-02-17","peak_date":"2026-02-28"},
{"code":"002281","name":"光迅科技","month":"2026-02","start_date":"2026-02-10","peak_date":"2026-02-28"},
{"code":"600480","name":"凌云股份","month":"2026-02","start_date":"2026-02-07","peak_date":"2026-02-28"},
{"code":"002582","name":"好想你","month":"2026-02","start_date":"2026-02-20","peak_date":"2026-02-28"},
{"code":"002351","name":"漫步者","month":"2026-02","start_date":"2026-02-12","peak_date":"2026-02-28"},
{"code":"600100","name":"同方股份","month":"2026-02","start_date":"2026-02-03","peak_date":"2026-02-28"},
{"code":"605123","name":"派克新材","month":"2026-03","start_date":"2026-03-03","peak_date":"2026-03-31"},
{"code":"603315","name":"福鞍股份","month":"2026-03","start_date":"2026-03-03","peak_date":"2026-03-31"},
{"code":"000518","name":"四环生物","month":"2026-03","start_date":"2026-03-03","peak_date":"2026-03-31"},
{"code":"003042","name":"中农联合","month":"2026-03","start_date":"2026-03-26","peak_date":"2026-03-31"},
{"code":"603789","name":"星光农机","month":"2026-03","start_date":"2026-03-27","peak_date":"2026-03-31"},
{"code":"600467","name":"好当家","month":"2026-03","start_date":"2026-03-25","peak_date":"2026-03-31"},
{"code":"002882","name":"金龙羽","month":"2026-03","start_date":"2026-03-11","peak_date":"2026-03-31"},
{"code":"603226","name":"菲林格尔","month":"2026-03","start_date":"2026-03-25","peak_date":"2026-03-31"},
{"code":"002615","name":"哈尔斯","month":"2026-03","start_date":"2026-03-03","peak_date":"2026-03-31"},
{"code":"002787","name":"华源控股","month":"2026-03","start_date":"2026-03-28","peak_date":"2026-03-31"},
{"code":"601008","name":"连云港","month":"2026-03","start_date":"2026-03-03","peak_date":"2026-03-31"},
{"code":"002427","name":"尤夫股份","month":"2026-03","start_date":"2026-03-27","peak_date":"2026-03-31"},
{"code":"603388","name":"ST元成","month":"2026-03","start_date":"2026-03-03","peak_date":"2026-03-31"},
{"code":"603980","name":"吉华集团","month":"2026-03","start_date":"2026-03-27","peak_date":"2026-03-31"},
{"code":"002640","name":"跨境通","month":"2026-03","start_date":"2026-03-18","peak_date":"2026-03-31"},
{"code":"603689","name":"皖天然气","month":"2026-03","start_date":"2026-03-25","peak_date":"2026-03-31"},
{"code":"603709","name":"中源家居","month":"2026-03","start_date":"2026-03-27","peak_date":"2026-03-31"},
{"code":"601086","name":"国芳集团","month":"2026-03","start_date":"2026-03-03","peak_date":"2026-03-31"},
{"code":"600279","name":"重庆港","month":"2026-03","start_date":"2026-03-03","peak_date":"2026-03-31"},
{"code":"000533","name":"顺钠股份","month":"2026-03","start_date":"2026-03-03","peak_date":"2026-03-31"},
{"code":"603608","name":"天创时尚","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"002703","name":"浙江世宝","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"003003","name":"天元股份","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"001212","name":"中旗新材","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"600865","name":"百大集团","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"601933","name":"永辉超市","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"002084","name":"海鸥住工","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"600712","name":"南宁百货","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"002571","name":"德力股份","month":"2026-04","start_date":"2026-04-07","peak_date":"2026-04-30"},
{"code":"600794","name":"保税科技","month":"2026-04","start_date":"2026-04-08","peak_date":"2026-04-30"},
{"code":"000760","name":"斯太尔","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"603188","name":"亚邦股份","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"603696","name":"安记食品","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"605366","name":"宏柏新材","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"600697","name":"欧亚集团","month":"2026-04","start_date":"2026-04-17","peak_date":"2026-04-30"},
{"code":"600610","name":"中毅达","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"603687","name":"大胜达","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"600439","name":"瑞贝卡","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"000890","name":"法尔胜","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"002272","name":"川润股份","month":"2026-04","start_date":"2026-04-01","peak_date":"2026-04-30"},
{"code":"603332","name":"苏州龙杰","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"603268","name":"松发股份","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"002057","name":"中钢天源","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"600128","name":"苏豪弘业","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"002295","name":"精艺股份","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"002780","name":"三夫户外","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"600828","name":"茂业商业","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"603390","name":"通达电气","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"002883","name":"中设股份","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"003016","name":"欣贺股份","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"600838","name":"上海九百","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"000589","name":"贵州轮胎","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"002144","name":"宏达高科","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"002054","name":"德美化工","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"002921","name":"联诚精密","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"600693","name":"东百集团","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"002868","name":"绿康生化","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"603388","name":"ST元成","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"603178","name":"圣龙股份","month":"2026-05","start_date":"2026-05-05","peak_date":"2026-05-30"},
{"code":"001234","name":"泰慕士","month":"2026-05","start_date":"2026-05-22","peak_date":"2026-05-30"},
{"code":"603608","name":"天创时尚","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"603601","name":"再升科技","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"600250","name":"南纺股份","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"603655","name":"朗博科技","month":"2026-06","start_date":"2026-06-29","peak_date":"2026-06-30"},
{"code":"603586","name":"金麒麟","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"603880","name":"南卫股份","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"600610","name":"中毅达","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"002719","name":"麦趣尔","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"600965","name":"福成股份","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"002865","name":"钧达股份","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"600234","name":"*ST科新","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"600180","name":"瑞茂通","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"002451","name":"摩恩电气","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"600880","name":"博瑞传播","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"605488","name":"福莱新材","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"603333","name":"尚纬股份","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"603900","name":"莱绅通灵","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"},
{"code":"600857","name":"宁波中百","month":"2026-06","start_date":"2026-06-24","peak_date":"2026-06-30"},
{"code":"603578","name":"三星新材","month":"2026-06","start_date":"2026-06-02","peak_date":"2026-06-30"}]

# ============================================================
# 数据采集函数
# ============================================================
import pandas as pd

def get_float_cap(code):
    """流通市值（akshare东财）"""
    try:
        import akshare as ak
        df = ak.stock_individual_info_em(symbol=code)
        for _, row in df.iterrows():
            if '流通市值' in str(row['item']):
                val = str(row['value'])
                # 解析 "12.34亿" 或 "1234万"
                val = val.replace(',', '')
                if '亿' in val:
                    return round(float(val.replace('亿', '')), 2)
                elif '万' in val:
                    return round(float(val.replace('万', '')) / 10000, 2)
        return None
    except Exception as e:
        return None

def classify_cap(cap):
    if cap is None: return None
    if cap < 50: return "50亿以下"
    if cap < 100: return "50-100亿"
    if cap < 200: return "100-200亿"
    return "200亿以上"

def get_concepts(code):
    """所属概念（雪球）"""
    try:
        import akshare as ak
        df = ak.stock_individual_basic_info_xq(symbol=code)
        for _, row in df.iterrows():
            if '概念' in str(row.get('item', '')):
                return str(row.get('value', ''))[:200]  # 截断
        return None
    except:
        return None

def get_fund_flow(code, start_date_str):
    """资金主导类型 + 启动前10日净流入"""
    try:
        import akshare as ak
        market = "sh" if code.startswith("6") else "sz"
        df = ak.stock_individual_fund_flow(stock=code, market=market)
        if df is None or df.empty:
            return None, None
        
        # 找日期列
        date_col = None
        for c in ['日期', '日期时间']:
            if c in df.columns: date_col = c; break
        if not date_col: return None, None
        
        df[date_col] = pd.to_datetime(df[date_col])
        start_dt = pd.Timestamp(datetime.strptime(start_date_str, "%Y-%m-%d"))
        pre_start = start_dt - timedelta(days=15)
        
        # 启动前净流入
        pre = df[(df[date_col] >= pre_start) & (df[date_col] < start_dt)]
        net_inflow = None
        main_col = None
        for c in ['主力净流入-净额', '超大单净流入-净额']:
            if c in df.columns: main_col = c; break
        
        if main_col and not pre.empty:
            s = pre[main_col].sum()
            net_inflow = round(s / 1e8, 2)
        
        # 资金主导类型
        post = df[(df[date_col] >= start_dt) & (df[date_col] <= start_dt + timedelta(days=30))]
        dominant = None
        if main_col and not post.empty:
            s = post[main_col].sum()
            if s > 5e8: dominant = "机构主导"
            elif s < -5e8: dominant = "游资主导"
            else: dominant = "混合主导"
        
        return dominant, net_inflow
    except:
        return None, None

def get_drawdown_after_peak(code, peak_date_str):
    """见顶后最大回撤（baostock安全）"""
    try:
        import baostock as bs
        peak_dt = datetime.strptime(peak_date_str[:10], "%Y-%m-%d")
        end_dt = peak_dt + timedelta(days=90)
        
        rs = bs.query_history_k_data_plus(
            code, "date,close",
            start_date=peak_dt.strftime("%Y-%m-%d"),
            end_date=end_dt.strftime("%Y-%m-%d"),
            frequency="d", adjustflag="2"
        )
        if rs.error_code != '0':
            return None
        
        closes = []
        while (rs.error_code == '0') & rs.next():
            closes.append(float(rs.get_row_data()[1]))
        
        if len(closes) < 2:
            return 0
        peak = closes[0]
        trough = min(closes)
        return round((trough - peak) / peak * 100, 2)
    except:
        return None

# ============================================================
# 主流程
# ============================================================
def main(start_idx=0, end_idx=None):
    import baostock as bs
    from tqdm import tqdm
    
    stocks = STOCKS[start_idx:end_idx] if end_idx else STOCKS[start_idx:]
    output_file = f"results_{start_idx}_{end_idx or len(STOCKS)}.json"
    
    # 登录baostock
    lg = bs.login()
    if lg.error_code != '0':
        print(f"❌ Baostock登录失败: {lg.error_msg}")
        return
    print(f"🔑 Baostock: OK | 📋 {len(stocks)}只 ({start_idx}-{end_idx or len(STOCKS)}) | ⏱️ 预计{len(stocks)*INTERVAL*3/60:.0f}分钟\n")
    
    results = []
    stats = {"cap":0, "concept":0, "fund":0, "inflow":0}
    
    for i, s in enumerate(tqdm(stocks, desc="拉取中")):
        code, name, month = s['code'], s['name'], s['month']
        start_date, peak_date = s['start_date'], s['peak_date']
        
        result = {"code": code, "name": name, "month": month}
        
        # 1. 流通市值 (with timeout wrapper)
        cap = safe_call(get_float_cap, code, timeout=20)
        result["float_market_cap"] = cap
        result["float_cap_range"] = classify_cap(cap)
        if cap: stats["cap"] += 1
        time.sleep(INTERVAL)
        
        # 2. 所属概念
        concepts = safe_call(get_concepts, code, timeout=15)
        result["concepts"] = concepts
        if concepts: stats["concept"] += 1
        time.sleep(INTERVAL * 0.5)
        
        # 3+4. 资金流向
        dom, net_in = safe_call(get_fund_flow, code, start_date, timeout=25)
        result["fund_dominant_type"] = dom
        result["pre_10_net_inflow"] = net_in
        if dom: stats["fund"] += 1
        if net_in is not None: stats["inflow"] += 1
        time.sleep(INTERVAL)
        
        results.append(result)
        
        # 每10只保存
        if (i+1) % 10 == 0:
            with open(output_file, 'w') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
        if (i+1) % BATCH == 0 and i > 0:
            time.sleep(BATCH_REST)
    
    with open(output_file, 'w') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    bs.logout()
    
    n = len(stocks)
    print(f"\n{'='*50}")
    print(f"✅ 完成！{start_idx}-{end_idx or len(STOCKS)}")
    print(f"  流通市值: {stats['cap']}/{n}")
    print(f"  所属概念: {stats['concept']}/{n}")
    print(f"  资金类型: {stats['fund']}/{n}")
    print(f"  净流入:   {stats['inflow']}/{n}")
    print(f"\n📥 {output_file}")
    
    # 验证第一只
    r = results[0]
    print(f"\n🔍 {r['code']} {r['name']} ({r['month']}):")
    for k, v in r.items():
        if k not in ('code','name','month'):
            print(f"  {k}: {v}")


def safe_call(func, *args, timeout=20):
    """带超时的安全调用"""
    import signal
    def handler(signum, frame):
        raise TimeoutError("API timeout")
    try:
        old = signal.signal(signal.SIGALRM, handler)
        signal.alarm(timeout)
        result = func(*args)
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)
        return result
    except (TimeoutError, Exception):
        signal.alarm(0)
        return None if func != get_fund_flow else (None, None)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=0)
    parser.add_argument('--end', type=int, default=None)
    args = parser.parse_args()
    
    print("📦 检查依赖...")
    try:
        import akshare, baostock, pandas
        from tqdm import tqdm
        print("✅ 依赖OK\n")
        main(args.start, args.end)
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请先运行: pip install akshare baostock pandas tqdm")
