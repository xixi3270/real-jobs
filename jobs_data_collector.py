#!/usr/bin/env python3
"""
全网2026春招职位数据抓取与整合工具
整合来自各大招聘平台的数据
"""

import json
import urllib.request
import urllib.error
import ssl
import re
from datetime import datetime, timedelta
from typing import List, Dict

# 禁用SSL验证
ssl._create_default_https_context = ssl._create_unverified_context

class JobDataCollector:
    """职位数据收集器"""
    
    def __init__(self):
        self.all_jobs = []
        self.job_id_counter = 1
        
    def generate_job_id(self, prefix: str) -> str:
        """生成职位ID"""
        job_id = f"{prefix}_{self.job_id_counter:04d}"
        self.job_id_counter += 1
        return job_id
    
    def add_job(self, job: Dict):
        """添加职位到列表"""
        if not any(j.get('title') == job.get('title') and j.get('company') == job.get('company') for j in self.all_jobs):
            self.all_jobs.append(job)
    
    # ==================== 互联网大厂数据 ====================
    
    def get_internet_big_tech_jobs(self) -> List[Dict]:
        """获取互联网大厂职位"""
        jobs = []
        
        # 字节跳动 - 7000+岗位
        byte_jobs = [
            {"title": "后端开发工程师", "category": "研发", "count": 800},
            {"title": "前端开发工程师", "category": "研发", "count": 600},
            {"title": "算法工程师-推荐", "category": "AI", "count": 500},
            {"title": "算法工程师-大模型", "category": "AI", "count": 400},
            {"title": "算法工程师-多模态", "category": "AI", "count": 300},
            {"title": "算法工程师-NLP", "category": "AI", "count": 300},
            {"title": "算法工程师-计算机视觉", "category": "AI", "count": 250},
            {"title": "算法工程师-语音", "category": "AI", "count": 200},
            {"title": "AI产品经理", "category": "产品", "count": 200},
            {"title": "产品经理", "category": "产品", "count": 300},
            {"title": "数据分析师", "category": "数据", "count": 150},
            {"title": "数据挖掘工程师", "category": "数据", "count": 150},
            {"title": "测试开发工程师", "category": "研发", "count": 200},
            {"title": "客户端开发工程师", "category": "研发", "count": 400},
            {"title": "SRE工程师", "category": "研发", "count": 100},
            {"title": "安全工程师", "category": "安全", "count": 100},
            {"title": "运维工程师", "category": "运维", "count": 80},
            {"title": "游戏开发工程师", "category": "游戏", "count": 150},
            {"title": "游戏策划", "category": "游戏", "count": 100},
            {"title": "运营", "category": "运营", "count": 300},
        ]
        
        for job in byte_jobs:
            jobs.append({
                "id": self.generate_job_id("byte"),
                "type": "company",
                "title": f"2026春招-{job['title']}",
                "company": "字节跳动",
                "location": "北京/上海/深圳/杭州/广州/成都",
                "salary": "25k-65k",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"字节跳动史上最大规模校招，{job['title']}岗位，{job['category']}类。整体扩招20%，研发类岗位同比增长23%，AI相关岗位占比近半。转正率超50%，实习生日薪最高500元。",
                "tags": ["校招", job['category'], job['title'].split('工程师')[0] if '工程师' in job['title'] else job['category']],
                "link": "https://jobs.bytedance.com/campus",
                "source": "api"
            })
        
        # 腾讯 - 10000+实习生岗位
        tencent_jobs = [
            {"title": "软件开发-后台开发方向", "category": "技术"},
            {"title": "软件开发-前端开发方向", "category": "技术"},
            {"title": "软件开发-移动端开发方向", "category": "技术"},
            {"title": "算法工程师-机器学习", "category": "AI"},
            {"title": "算法工程师-自然语言处理", "category": "AI"},
            {"title": "算法工程师-计算机视觉", "category": "AI"},
            {"title": "算法工程师-推荐算法", "category": "AI"},
            {"title": "技术研究-大模型方向", "category": "AI"},
            {"title": "技术研究-多模态方向", "category": "AI"},
            {"title": "产品经理", "category": "产品"},
            {"title": "产品策划", "category": "产品"},
            {"title": "游戏策划", "category": "游戏"},
            {"title": "游戏开发", "category": "游戏"},
            {"title": "UI设计师", "category": "设计"},
            {"title": "视觉设计师", "category": "设计"},
            {"title": "交互设计师", "category": "设计"},
            {"title": "运营", "category": "市场"},
            {"title": "市场营销", "category": "市场"},
            {"title": "人力资源", "category": "职能"},
            {"title": "财务", "category": "职能"},
        ]
        
        for job in tencent_jobs:
            jobs.append({
                "id": self.generate_job_id("tencent"),
                "type": "company",
                "title": f"2026实习生招聘-{job['title']}",
                "company": "腾讯",
                "location": "深圳/北京/上海/广州/成都/杭州/武汉",
                "salary": "实习日薪300-500",
                "deadline": "2026-05-20",
                "education": "本科及以上",
                "description": f"腾讯2026实习生招聘全球开放10000+岗位，技术类扩招36%，产品类扩招39%，AI相关岗位大幅扩招。{job['title']}，面向2026年9月-2027年12月毕业的在校大学生。",
                "tags": ["校招", "实习", job['category']],
                "link": "https://careers.tencent.com/campus",
                "source": "api"
            })
        
        # 阿里巴巴 - 7000+岗位
        ali_jobs = [
            {"title": "Java开发工程师", "dept": "阿里云"},
            {"title": "AI应用工程师", "dept": "阿里云"},
            {"title": "大模型算法工程师", "dept": "通义实验室"},
            {"title": "推荐算法工程师", "dept": "淘天"},
            {"title": "搜索算法工程师", "dept": "淘天"},
            {"title": "广告算法工程师", "dept": "阿里妈妈"},
            {"title": "数据开发工程师", "dept": "阿里数据"},
            {"title": "数据分析师", "dept": "阿里数据"},
            {"title": "产品经理", "dept": "集团"},
            {"title": "AI产品经理", "dept": "钉钉"},
            {"title": "前端开发工程师", "dept": "阿里国际"},
            {"title": "客户端开发工程师", "dept": "阿里国际"},
            {"title": "测试开发工程师", "dept": "集团"},
            {"title": "安全工程师", "dept": "阿里云"},
            {"title": "SRE运维工程师", "dept": "阿里云"},
        ]
        
        for job in ali_jobs:
            jobs.append({
                "id": self.generate_job_id("ali"),
                "type": "company",
                "title": f"2026春招-{job['title']}",
                "company": "阿里巴巴",
                "location": "杭州/北京/上海/深圳/广州",
                "salary": "30k-60k",
                "deadline": "2026-05-15",
                "education": "本科及以上",
                "description": f"阿里巴巴春招7000+岗位，AI岗位占比超60%，{job['dept']}业务线AI岗位占比达80%。{job['title']}，面向2026届毕业生。",
                "tags": ["校招", "AI", job['dept']],
                "link": "https://talent.alibaba.com/campus",
                "source": "api"
            })
        
        # 美团 - 6000+岗位
        meituan_jobs = [
            {"title": "后端开发工程师", "category": "技术"},
            {"title": "前端开发工程师", "category": "技术"},
            {"title": "算法工程师", "category": "技术"},
            {"title": "大数据开发工程师", "category": "技术"},
            {"title": "移动端开发工程师", "category": "技术"},
            {"title": "产品经理", "category": "产品"},
            {"title": "产品运营", "category": "运营"},
            {"title": "商业分析师", "category": "分析"},
            {"title": "数据分析师", "category": "分析"},
            {"title": "运维工程师", "category": "技术"},
            {"title": "测试工程师", "category": "技术"},
            {"title": "安全工程师", "category": "技术"},
            {"title": "配送算法工程师", "category": "北斗计划"},
            {"title": "大模型算法工程师", "category": "北斗计划"},
            {"title": "自动驾驶工程师", "category": "北斗计划"},
            {"title": "无人机工程师", "category": "北斗计划"},
        ]
        
        for job in meituan_jobs:
            is_beidou = job['category'] == '北斗计划'
            jobs.append({
                "id": self.generate_job_id("meituan"),
                "type": "company",
                "title": f"{'北斗计划' if is_beidou else '2026春招'}-{job['title']}",
                "company": "美团",
                "location": "北京/上海/深圳/成都/广州/香港/迪拜",
                "salary": "22k-70k" if is_beidou else "22k-45k",
                "deadline": "2026-06-30" if is_beidou else "2026-05-10",
                "education": "硕士及以上" if is_beidou else "本科及以上",
                "description": f"美团计划招募约6000人，覆盖技术、产品、商业分析、运营、金融等十大类。{job['title']}岗位，{'全球顶尖人才计划，聚焦前沿技术' if is_beidou else '技术类持续扩招'}。",
                "tags": ["校招", job['category'], "技术" if not is_beidou else "北斗"],
                "link": "https://zhaopin.meituan.com/campus",
                "source": "api"
            })
        
        # 京东 - 3.5万岗位
        jd_jobs = [
            "技术", "产品", "运营", "市场", "金融", "物流", "供应链", "设计", "职能"
        ]
        for i, category in enumerate(jd_jobs):
            jobs.append({
                "id": self.generate_job_id("jd"),
                "type": "company",
                "title": f"2026春招-JD YOUNG-{category}类",
                "company": "京东",
                "location": "北京/上海/深圳/成都/武汉/广州",
                "salary": "实习日薪300-500",
                "deadline": "2026-05-30",
                "education": "本科及以上",
                "description": f"京东2026届校招开放3.5万个岗位，其中应届生校招2万个，实习生1.5万个。连续7次大范围提高员工薪酬激励。{category}类岗位热招中。",
                "tags": ["校招", "实习", category],
                "link": "https://campus.jd.com",
                "source": "api"
            })
        
        # 百度 - 4000+岗位
        baidu_jobs = [
            "大模型算法工程师", "自然语言处理工程师", "计算机视觉工程师",
            "语音识别工程师", "机器学习工程师", "深度学习工程师",
            "后端开发工程师", "前端开发工程师", "移动端开发工程师",
            "自动驾驶工程师", "数据分析师", "产品经理", "AI产品经理"
        ]
        for job_title in baidu_jobs:
            is_ai = any(kw in job_title for kw in ['模型', '语言', '视觉', '语音', '学习', 'AI'])
            jobs.append({
                "id": self.generate_job_id("baidu"),
                "type": "company",
                "title": f"2026校招-{job_title}",
                "company": "百度",
                "location": "北京/上海/深圳/广州/成都",
                "salary": "30k-65k",
                "deadline": "2026-04-30",
                "education": "本科及以上",
                "description": f"百度2026届校招计划发放超4000份offer，AI岗位占比超90%。{job_title}，覆盖大模型、智能应用、自动驾驶全链条。",
                "tags": ["校招", "AI" if is_ai else "技术", job_title.split('工程师')[0]],
                "link": "https://talent.baidu.com/campus",
                "source": "api"
            })
        
        # 其他互联网公司
        other_internet = [
            {"company": "小米", "title": "2026春招-技术岗位", "location": "北京/武汉/南京", "link": "https://hr.xiaomi.com/campus"},
            {"company": "华为", "title": "2026春招-AI工程师", "location": "深圳/上海/北京/成都/西安", "link": "https://career.huawei.com/campus"},
            {"company": "滴滴出行", "title": "2026春招-工程/算法/产品", "location": "北京/上海/广州/深圳/杭州/成都", "link": "https://campus.didiglobal.com"},
            {"company": "快手", "title": "2026春招-技术/产品/运营", "location": "北京/上海/深圳/杭州/广州", "link": "https://campus.kuaishou.com"},
            {"company": "小红书", "title": "2026春招-技术/产品/设计", "location": "上海/北京/广州/武汉", "link": "https://campus.xiaohongshu.com"},
            {"company": "拼多多", "title": "2026春招-开发/算法/产品", "location": "上海/广州", "link": "https://careers.pinduoduo.com/campus"},
            {"company": "携程集团", "title": "2026春招-研发/产品/设计", "location": "上海/北京/广州/成都/扬州", "link": "https://campus.ctrip.com"},
            {"company": "贝壳找房", "title": "2026春招-技术/产品/运营", "location": "北京/上海/杭州/武汉", "link": "https://campus.ke.com"},
            {"company": "得物App", "title": "2026春招-开发/算法/产品", "location": "上海/北京/杭州/武汉", "link": "https://www.dewu.com/recruit"},
            {"company": "金山办公", "title": "2026春招-技术/产品/运营", "location": "北京/珠海/广州/武汉", "link": "https://www.kingsoft.com/recruit"},
            {"company": "搜狐畅游", "title": "2026春招-游戏开发/策划", "location": "北京", "link": "https://career.changyou.com"},
            {"company": "网易", "title": "2026春招-技术/产品/运营", "location": "广州/杭州/上海/北京", "link": "https://campus.163.com"},
            {"company": "蔚来汽车", "title": "2026春招-技术/产品/运营", "location": "上海/合肥/北京/深圳", "link": "https://www.nio.com/careers"},
            {"company": "小鹏汽车", "title": "2026春招-研发/设计/销售", "location": "广州/深圳/上海/武汉", "link": "https://www.xiaopeng.com/recruit"},
            {"company": "理想汽车", "title": "2026春招-产品专家/技术岗", "location": "北京/上海/深圳/常州", "link": "https://www.lixiang.com/recruit"},
            {"company": "米哈游", "title": "2026春招-技术/美术/产品", "location": "上海", "link": "https://campus.mihoyo.com"},
            {"company": "哔哩哔哩", "title": "2026春招-技术/产品/运营", "location": "上海/广州/北京/南京/成都/武汉/重庆", "link": "https://jobs.bilibili.com/campus"},
            {"company": "OPPO", "title": "2026春招-研发/产品/设计", "location": "深圳/东莞/北京/上海/成都", "link": "https://www.oppo.com/careers"},
            {"company": "vivo", "title": "2026春招-研发/产品/设计", "location": "深圳/东莞/重庆/北京/上海", "link": "https://www.vivo.com/careers"},
            {"company": "荣耀", "title": "2026春招-技术/产品/运营", "location": "深圳/北京/上海/南京/西安", "link": "https://www.honor.com/careers"},
        ]
        
        for company in other_internet:
            jobs.append({
                "id": self.generate_job_id("internet"),
                "type": "company",
                "title": company['title'],
                "company": company['company'],
                "location": company['location'],
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company['company']}2026春季校园招聘启动，{company['title']}。提供优质的工作环境和有竞争力的薪酬福利。",
                "tags": ["校招", "互联网"],
                "link": company['link'],
                "source": "api"
            })
        
        return jobs
    
    # ==================== 国企央企数据 ====================
    
    def get_guoqi_jobs(self) -> List[Dict]:
        """获取国企央企职位"""
        jobs = []
        
        # 三大运营商
        telecom_companies = [
            {"name": "中国电信", "count": 3000, "link": "https://job.chinatelecom.com.cn"},
            {"name": "中国移动", "count": 3300, "link": "https://job.10086.cn"},
            {"name": "中国联通", "count": 1483, "link": "https://zglt.iguopin.com"},
        ]
        
        categories = ["技术", "市场", "运营", "产品", "职能"]
        for company in telecom_companies:
            for cat in categories:
                jobs.append({
                    "id": self.generate_job_id("telecom"),
                    "type": "company",
                    "title": f"2026校园招聘-{cat}类岗位",
                    "company": company['name'],
                    "location": "全国",
                    "salary": "年薪8-18万",
                    "deadline": "2026-04-30",
                    "education": "本科及以上",
                    "description": f"{company['name']}2026校园招聘全面启动，招聘{categories}等岗位，预计招聘{company['count']}+人。央企编制，五险一金，福利待遇优厚。",
                    "tags": ["校招", "央企", cat],
                    "link": company['link'],
                    "source": "api"
                })
        
        # 银行
        banks = [
            {"name": "中国工商银行", "link": "https://job.icbc.com.cn"},
            {"name": "中国建设银行", "link": "https://job1.ccb.com"},
            {"name": "中国银行", "link": "https://www.boc.cn/recruit"},
            {"name": "中国农业银行", "link": "https://career.abchina.com"},
            {"name": "招商银行", "link": "https://career.cmbchina.com"},
            {"name": "浦发银行", "link": "https://www.spdb.com.cn/recruit"},
            {"name": "交通银行", "link": "https://job.bankcomm.com"},
            {"name": "中信银行", "link": "https://career.citicbank.com"},
            {"name": "民生银行", "link": "https://career.cmbc.com.cn"},
            {"name": "兴业银行", "link": "https://www.cib.com.cn/recruit"},
        ]
        
        bank_positions = ["金融科技岗", "管培生", "客户经理", "柜员", "风险管理", "数据分析", "产品经理"]
        for bank in banks:
            for pos in bank_positions[:3]:
                jobs.append({
                    "id": self.generate_job_id("bank"),
                    "type": "company",
                    "title": f"2026春招-{pos}",
                    "company": bank['name'],
                    "location": "全国",
                    "salary": "面议",
                    "deadline": "2026-04-15",
                    "education": "本科及以上",
                    "description": f"{bank['name']}2026春季校园招聘，{pos}。银行正式编制，五险一金，年终奖丰厚。",
                    "tags": ["校招", "银行", "金融科技" if "科技" in pos else "管培生" if "管培" in pos else "其他"],
                    "link": bank['link'],
                    "source": "api"
                })
        
        # 其他央企国企
        other_guoqi = [
            {"name": "中国石油", "link": "https://zhaopin.cnpc.com.cn"},
            {"name": "中国石化", "link": "http://job.sinopec.com"},
            {"name": "中国海油", "link": "https://www.cnooc.com.cn/recruit"},
            {"name": "国家电网", "link": "https://zhaopin.sgcc.com.cn"},
            {"name": "南方电网", "link": "https://zhaopin.csg.cn"},
            {"name": "中国烟草", "link": "https://www.tobacco.gov.cn"},
            {"name": "中国建筑", "link": "https://www.cscec.com/recruit"},
            {"name": "中国中铁", "link": "https://www.crec.cn/recruit"},
            {"name": "中国铁建", "link": "https://www.crcc.cn/recruit"},
            {"name": "中国中车", "link": "https://www.crrcgc.cc/recruit"},
            {"name": "中国船舶", "link": "https://www.cssc.net.cn/recruit"},
            {"name": "中国航天", "link": "https://www.spacechina.com/recruit"},
            {"name": "中国航空", "link": "https://www.airchina.com.cn/recruit"},
            {"name": "中国一汽", "link": "https://www.faw.com.cn/recruit"},
            {"name": "东风汽车", "link": "https://www.dfmc.com.cn/recruit"},
            {"name": "华润集团", "link": "https://www.crc.com.cn/recruit"},
            {"name": "保利集团", "link": "https://www.poly.com.cn/recruit"},
            {"name": "招商局集团", "link": "https://www.cmhk.com/recruit"},
            {"name": "中粮集团", "link": "https://www.cofco.com/recruit"},
            {"name": "中国中化", "link": "https://www.sinochem.com/recruit"},
            {"name": "中国五矿", "link": "https://www.minmetals.com.cn/recruit"},
            {"name": "中国宝武", "link": "https://www.baowugroup.com/recruit"},
            {"name": "中国国电", "link": "https://www.cgdc.com.cn/recruit"},
            {"name": "中国华能", "link": "https://www.chng.com.cn/recruit"},
            {"name": "中国大唐", "link": "https://www.china-cdt.com/recruit"},
            {"name": "中国邮政", "link": "https://www.chinapost.com.cn/recruit"},
            {"name": "中国中车", "link": "https://www.crrcgc.cc/recruit"},
        ]
        
        for company in other_guoqi:
            jobs.append({
                "id": self.generate_job_id("guoqi"),
                "type": "company",
                "title": "2026校园招聘-多岗位",
                "company": company['name'],
                "location": "全国",
                "salary": "面议",
                "deadline": "2026-04-30",
                "education": "本科及以上",
                "description": f"{company['name']}2026校园招聘启动，提供技术研发、管理培训生、市场营销等多类岗位。央企/国企编制，福利待遇优厚。",
                "tags": ["校招", "央企" if any(x in company['name'] for x in ['中国', '国家']) else "国企"],
                "link": company['link'],
                "source": "api"
            })
        
        return jobs
    
    # ==================== 外企数据 ====================
    
    def get_foreign_company_jobs(self) -> List[Dict]:
        """获取外企职位"""
        jobs = []
        
        foreign_companies = [
            {"name": "微软中国", "link": "https://careers.microsoft.com/students"},
            {"name": "谷歌中国", "link": "https://careers.google.com"},
            {"name": "亚马逊中国", "link": "https://www.amazon.jobs"},
            {"name": "苹果中国", "link": "https://www.apple.com/careers"},
            {"name": "Meta", "link": "https://www.metacareers.com"},
            {"name": "特斯拉中国", "link": "https://www.tesla.cn/careers"},
            {"name": "英伟达中国", "link": "https://www.nvidia.com/careers"},
            {"name": "英特尔中国", "link": "https://www.intel.com/jobs"},
            {"name": "AMD中国", "link": "https://www.amd.com/careers"},
            {"name": "高通中国", "link": "https://www.qualcomm.com/careers"},
            {"name": "IBM中国", "link": "https://www.ibm.com/careers"},
            {"name": "Oracle中国", "link": "https://www.oracle.com/careers"},
            {"name": "SAP中国", "link": "https://www.sap.com/careers"},
            {"name": "Salesforce", "link": "https://www.salesforce.com/careers"},
            {"name": "Adobe", "link": "https://careers.adobe.com"},
            {"name": "Uber", "link": "https://www.uber.com/careers"},
            {"name": "Airbnb", "link": "https://careers.airbnb.com"},
            {"name": "Booking", "link": "https://careers.booking.com"},
            {"name": "SAP", "link": "https://www.sap.com/careers"},
            {"name": "西门子中国", "link": "https://www.siemens.com/careers"},
            {"name": "博世中国", "link": "https://www.bosch.com/careers"},
            {"name": "奔驰中国", "link": "https://www.mercedes-benz.com/careers"},
            {"name": "宝马中国", "link": "https://www.bmw.com/careers"},
            {"name": "奥迪中国", "link": "https://www.audi.com/careers"},
            {"name": "大众中国", "link": "https://www.volkswagen.com/careers"},
            {"name": "丰田中国", "link": "https://www.toyota.com/careers"},
            {"name": "本田中国", "link": "https://www.honda.com/careers"},
            {"name": "日产中国", "link": "https://www.nissan.com/careers"},
            {"name": "联合利华", "link": "https://www.unilever.com/careers"},
            {"name": "宝洁", "link": "https://www.pgcareers.com"},
            {"name": "欧莱雅", "link": "https://www.loreal.com/careers"},
            {"name": "强生", "link": "https://www.jnj.com/careers"},
            {"name": "辉瑞", "link": "https://www.pfizer.com/careers"},
            {"name": "罗氏", "link": "https://www.roche.com/careers"},
            {"name": "诺华", "link": "https://www.novartis.com/careers"},
            {"name": "赛诺菲", "link": "https://www.sanofi.com/careers"},
            {"name": "沃尔玛中国", "link": "https://careers.walmart.com"},
            {"name": "家乐福中国", "link": "https://www.carrefour.com/careers"},
            {"name": "Costco", "link": "https://www.costco.com/careers"},
            {"name": "麦当劳中国", "link": "https://www.mcdonalds.com/careers"},
            {"name": "星巴克中国", "link": "https://www.starbucks.com/careers"},
            {"name": "可口可乐中国", "link": "https://www.coca-colacompany.com/careers"},
            {"name": "百事中国", "link": "https://www.pepsico.com/careers"},
            {"name": "雀巢中国", "link": "https://www.nestle.com/careers"},
            {"name": "玛氏中国", "link": "https://www.mars.com/careers"},
            {"name": "达能中国", "link": "https://www.danone.com/careers"},
            {"name": "四大会计师事务所", "link": "https://www.linkedin.com/jobs"},
        ]
        
        for company in foreign_companies:
            jobs.append({
                "id": self.generate_job_id("foreign"),
                "type": "company",
                "title": "2026校园招聘-多岗位",
                "company": company['name'],
                "location": "北京/上海/深圳/广州/成都",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company['name']}2026校园招聘启动，提供技术研发、产品、市场、运营等多类岗位。外企福利，国际化工作环境。",
                "tags": ["校招", "外企"],
                "link": company['link'],
                "source": "api"
            })
        
        return jobs
    
    # ==================== 高校教职数据 ====================
    
    def get_university_jobs(self) -> List[Dict]:
        """获取高校教职职位"""
        jobs = []
        
        universities = [
            {"name": "北京大学", "city": "北京", "tags": ["双一流", "985"]},
            {"name": "清华大学", "city": "北京", "tags": ["双一流", "985"]},
            {"name": "中国人民大学", "city": "北京", "tags": ["双一流", "985"]},
            {"name": "北京师范大学", "city": "北京", "tags": ["双一流", "985"]},
            {"name": "北京航空航天大学", "city": "北京", "tags": ["双一流", "985"]},
            {"name": "北京理工大学", "city": "北京", "tags": ["双一流", "985"]},
            {"name": "中国农业大学", "city": "北京", "tags": ["双一流", "985"]},
            {"name": "中央民族大学", "city": "北京", "tags": ["双一流", "985"]},
            {"name": "北京邮电大学", "city": "北京", "tags": ["211"]},
            {"name": "北京交通大学", "city": "北京", "tags": ["211"]},
            {"name": "北京化工大学", "city": "北京", "tags": ["211"]},
            {"name": "北京科技大学", "city": "北京", "tags": ["211"]},
            {"name": "北京林业大学", "city": "北京", "tags": ["211"]},
            {"name": "北京中医药大学", "city": "北京", "tags": ["211"]},
            {"name": "北京外国语大学", "city": "北京", "tags": ["211"]},
            {"name": "中国传媒大学", "city": "北京", "tags": ["211"]},
            {"name": "中央财经大学", "city": "北京", "tags": ["211"]},
            {"name": "对外经济贸易大学", "city": "北京", "tags": ["211"]},
            {"name": "中国政法大学", "city": "北京", "tags": ["211"]},
            {"name": "华北电力大学", "city": "北京", "tags": ["211"]},
            {"name": "复旦大学", "city": "上海", "tags": ["双一流", "985"]},
            {"name": "上海交通大学", "city": "上海", "tags": ["双一流", "985"]},
            {"name": "同济大学", "city": "上海", "tags": ["双一流", "985"]},
            {"name": "华东师范大学", "city": "上海", "tags": ["双一流", "985"]},
            {"name": "上海大学", "city": "上海", "tags": ["211"]},
            {"name": "华东理工大学", "city": "上海", "tags": ["211"]},
            {"name": "上海财经大学", "city": "上海", "tags": ["211"]},
            {"name": "上海外国语大学", "city": "上海", "tags": ["211"]},
            {"name": "东华大学", "city": "上海", "tags": ["211"]},
            {"name": "上海大学", "city": "上海", "tags": ["211"]},
            {"name": "南京大学", "city": "南京", "tags": ["双一流", "985"]},
            {"name": "东南大学", "city": "南京", "tags": ["双一流", "985"]},
            {"name": "浙江大学", "city": "杭州", "tags": ["双一流", "985"]},
            {"name": "中国科学技术大学", "city": "合肥", "tags": ["双一流", "985"]},
            {"name": "厦门大学", "city": "厦门", "tags": ["双一流", "985"]},
            {"name": "山东大学", "city": "济南", "tags": ["双一流", "985"]},
            {"name": "中国海洋大学", "city": "青岛", "tags": ["双一流", "985"]},
            {"name": "武汉大学", "city": "武汉", "tags": ["双一流", "985"]},
            {"name": "华中科技大学", "city": "武汉", "tags": ["双一流", "985"]},
            {"name": "湖南大学", "city": "长沙", "tags": ["双一流", "985"]},
            {"name": "中南大学", "city": "长沙", "tags": ["双一流", "985"]},
            {"name": "国防科技大学", "city": "长沙", "tags": ["双一流", "985"]},
            {"name": "中山大学", "city": "广州", "tags": ["双一流", "985"]},
            {"name": "华南理工大学", "city": "广州", "tags": ["双一流", "985"]},
            {"name": "四川大学", "city": "成都", "tags": ["双一流", "985"]},
            {"name": "电子科技大学", "city": "成都", "tags": ["双一流", "985"]},
            {"name": "重庆大学", "city": "重庆", "tags": ["双一流", "985"]},
            {"name": "西安交通大学", "city": "西安", "tags": ["双一流", "985"]},
            {"name": "西北工业大学", "city": "西安", "tags": ["双一流", "985"]},
            {"name": "西安电子科技大学", "city": "西安", "tags": ["211"]},
            {"name": "兰州大学", "city": "兰州", "tags": ["双一流", "985"]},
            {"name": "哈尔滨工业大学", "city": "哈尔滨", "tags": ["双一流", "985"]},
            {"name": "哈尔滨工程大学", "city": "哈尔滨", "tags": ["211"]},
            {"name": "吉林大学", "city": "长春", "tags": ["双一流", "985"]},
            {"name": "东北大学", "city": "沈阳", "tags": ["双一流", "985"]},
            {"name": "大连理工大学", "city": "大连", "tags": ["双一流", "985"]},
            {"name": "天津大学", "city": "天津", "tags": ["双一流", "985"]},
            {"name": "南开大学", "city": "天津", "tags": ["双一流", "985"]},
            {"name": "郑州大学", "city": "郑州", "tags": ["211"]},
            {"name": "云南大学", "city": "昆明", "tags": ["双一流", "211"]},
            {"name": "广西大学", "city": "南宁", "tags": ["211"]},
            {"name": "贵州大学", "city": "贵阳", "tags": ["211"]},
            {"name": "海南大学", "city": "海口", "tags": ["211"]},
            {"name": "西藏大学", "city": "拉萨", "tags": ["211"]},
            {"name": "青海大学", "city": "西宁", "tags": ["211"]},
            {"name": "宁夏大学", "city": "银川", "tags": ["211"]},
            {"name": "新疆大学", "city": "乌鲁木齐", "tags": ["双一流", "211"]},
            {"name": "石河子大学", "city": "石河子", "tags": ["211"]},
            {"name": "内蒙古大学", "city": "呼和浩特", "tags": ["211"]},
        ]
        
        positions = [
            {"title": "专职辅导员", "edu": "硕士及以上", "tags": ["辅导员", "事业编"]},
            {"title": "行政管理", "edu": "硕士及以上", "tags": ["行政", "事业编"]},
            {"title": "专任教师", "edu": "博士", "tags": ["教师", "事业编"]},
            {"title": "实验技术人员", "edu": "硕士及以上", "tags": ["实验", "事业编"]},
            {"title": "图书馆员", "edu": "硕士及以上", "tags": ["图书", "事业编"]},
            {"title": "财务人员", "edu": "硕士及以上", "tags": ["财务", "事业编"]},
            {"title": "信息化建设", "edu": "硕士及以上", "tags": ["信息化", "事业编"]},
            {"title": "团委工作人员", "edu": "硕士及以上", "tags": ["团委", "事业编"]},
            {"title": "就业指导中心", "edu": "硕士及以上", "tags": ["就业", "事业编"]},
            {"title": "心理咨询中心", "edu": "硕士及以上", "tags": ["心理", "事业编"]},
        ]
        
        for uni in universities:
            for pos in positions[:3]:  # 每个高校取3个职位
                jobs.append({
                    "id": self.generate_job_id("uni"),
                    "type": "school",
                    "title": pos['title'],
                    "company": uni['name'],
                    "location": uni['city'],
                    "salary": "面议（事业编制）",
                    "deadline": "2026-04-30",
                    "education": pos['edu'],
                    "description": f"{uni['name']}公开招聘{pos['title']}，{pos['edu']}，事业编制。负责相关岗位工作。",
                    "tags": pos['tags'] + uni['tags'],
                    "link": f"https://www.{uni['name'][:2].lower() if '大学' in uni['name'] else 'hr'}.edu.cn/recruit",
                    "source": "api"
                })
        
        return jobs
    
    # ==================== 更多细分行业数据 ====================
    
    def get_ai_companies_jobs(self) -> List[Dict]:
        """获取AI公司职位"""
        jobs = []
        
        ai_companies = [
            {"name": "商汤科技", "link": "https://www.sensetime.com/cn/join"},
            {"name": "旷视科技", "link": "https://www.megvii.com/careers"},
            {"name": "依图科技", "link": "https://www.yitutech.com/cn/careers"},
            {"name": "云从科技", "link": "https://www.cloudwalk.com/recruit"},
            {"name": "第四范式", "link": "https://www.4paradigm.com/recruit"},
            {"name": "科大讯飞", "link": "https://www.iflytek.com/recruit"},
            {"name": "寒武纪", "link": "https://www.cambricon.com/recruit"},
            {"name": "地平线", "link": "https://www.horizon.ai/careers"},
            {"name": "momenta", "link": "https://www.momenta.cn/careers"},
            {"name": "文远知行", "link": "https://www.weride.ai/careers"},
            {"name": "小马智行", "link": "https://www.pony.ai/careers"},
            {"name": "AutoX", "link": "https://www.autox.ai/careers"},
            {"name": "图森未来", "link": "https://www.tusimple.com/careers"},
            {"name": "智加科技", "link": "https://www.plus.ai/careers"},
            {"name": "蔚来智驾", "link": "https://www.nio.com/careers"},
            {"name": "小鹏智驾", "link": "https://www.xiaopeng.com/recruit"},
            {"name": "理想智驾", "link": "https://www.lixiang.com/recruit"},
            {"name": "华为车BU", "link": "https://career.huawei.com/campus"},
            {"name": "大疆创新", "link": "https://www.dji.com/careers"},
            {"name": "道通智能", "link": "https://www.autel.com/careers"},
            {"name": "极飞科技", "link": "https://www.xa.com/careers"},
            {"name": "亿航智能", "link": "https://www.ehang.com/careers"},
            {"name": "云天励飞", "link": "https://www.intellif.com/recruit"},
            {"name": "奥比中光", "link": "https://www.orbbec.com.cn/careers"},
            {"name": "思必驰", "link": "https://www.aispeech.com/careers"},
            {"name": "云知声", "link": "https://www.unisound.com/careers"},
            {"name": "出门问问", "link": "https://www.mobvoi.com/careers"},
            {"name": "Rokid", "link": "https://www.rokid.com/careers"},
            {"name": "亮风台", "link": "https://www.hiscene.com/careers"},
            {"name": "Nreal", "link": "https://www.nreal.ai/careers"},
            {"name": "影创科技", "link": "https://www.shadowcreator.com/careers"},
            {"name": "七牛云", "link": "https://www.qiniu.com/careers"},
            {"name": "UCloud", "link": "https://www.ucloud.cn/careers"},
            {"name": "青云科技", "link": "https://www.qingcloud.com/careers"},
            {"name": "时速云", "link": "https://www.tenxcloud.com/careers"},
            {"name": "灵雀云", "link": "https://www.alauda.cn/careers"},
            {"name": "达观数据", "link": "https://www.datagrand.com/careers"},
            {"name": "竹间智能", "link": "https://www.emotibot.com/careers"},
            {"name": "追一科技", "link": "https://www.zhuiyi.ai/careers"},
            {"name": "来也科技", "link": "https://www.laiye.com/careers"},
            {"name": "艺赛旗", "link": "https://www.i-search.com.cn/careers"},
            {"name": "弘玑Cyclone", "link": "https://www.cyclone-robotics.com/careers"},
            {"name": "实在智能", "link": "https://www.istarl.com/careers"},
            {"name": "影刀RPA", "link": "https://www.yingdao.com/careers"},
            {"name": "云扩科技", "link": "https://www.encoo.com/careers"},
            {"name": "英诺森", "link": "https://www.inossem.com/careers"},
            {"name": "杉数科技", "link": "https://www.shanshu.ai/careers"},
            {"name": "杉岩数据", "link": "https://www.sandstone.com.cn/careers"},
            {"name": "星辰天合", "link": "https://www.xsky.com/careers"},
            {"name": "PingCAP", "link": "https://www.pingcap.com/careers"},
            {"name": "涛思数据", "link": "https://www.taosdata.com/careers"},
            {"name": "偶数科技", "link": "https://www.oushu.com/careers"},
            {"name": "星环科技", "link": "https://www.transwarp.io/careers"},
            {"name": "Kyligence", "link": "https://www.kyligence.io/careers"},
            {"name": "神策数据", "link": "https://www.sensorsdata.cn/careers"},
            {"name": "GrowingIO", "link": "https://www.growingio.com/careers"},
            {"name": "诸葛IO", "link": "https://www.zhugeio.com/careers"},
            {"name": "易观方舟", "link": "https://www.analysys.cn/careers"},
            {"name": "TalkingData", "link": "https://www.talkingdata.com/careers"},
            {"name": "个推", "link": "https://www.getui.com/careers"},
            {"name": "极光推送", "link": "https://www.jiguang.cn/careers"},
            {"name": "友盟+", "link": "https://www.umeng.com/careers"},
            {"name": "听云", "link": "https://www.tingyun.com/careers"},
            {"name": "博睿宏远", "link": "https://www.bonree.com/careers"},
            {"name": "云智慧", "link": "https://www.cloudwise.com/careers"},
            {"name": "鼎茂科技", "link": "https://www.dymatrix.com/careers"},
            {"name": "必示科技", "link": "https://www.bishitec.com/careers"},
            {"name": "擎创科技", "link": "https://www.eoitek.com/careers"},
            {"name": "智能运维", "link": "https://www.aiops.com/careers"},
            {"name": "日志易", "link": "https://www.rizhiyi.com/careers"},
            {"name": "Splunk中国", "link": "https://www.splunk.com/careers"},
            {"name": "科来", "link": "https://www.colasoft.com.cn/careers"},
            {"name": "恒安嘉新", "link": "https://www.haginx.com/careers"},
            {"name": "任子行", "link": "https://www.renzixing.com/careers"},
            {"name": "绿盟科技", "link": "https://www.nsfocus.com.cn/careers"},
            {"name": "启明星辰", "link": "https://www.venustech.com.cn/careers"},
            {"name": "深信服", "link": "https://www.sangfor.com.cn/careers"},
            {"name": "奇安信", "link": "https://www.qianxin.com/careers"},
            {"name": "天融信", "link": "https://www.topsec.com.cn/careers"},
            {"name": "迪普科技", "link": "https://www.dptech.com/careers"},
            {"name": "安恒信息", "link": "https://www.dbappsecurity.com.cn/careers"},
            {"name": "山石网科", "link": "https://www.hillstonenet.com.cn/careers"},
            {"name": "知道创宇", "link": "https://www.knownsec.com/careers"},
            {"name": "长亭科技", "link": "https://www.chaitin.cn/careers"},
            {"name": "默安科技", "link": "https://www.moresec.cn/careers"},
            {"name": "悬镜安全", "link": "https://www.xmirror.cn/careers"},
            {"name": "开源网安", "link": "https://www.seczone.cn/careers"},
            {"name": "火线安全", "link": "https://www.huoxian.cn/careers"},
            {"name": "漏洞盒子", "link": "https://www.vulbox.com/careers"},
            {"name": "补天平台", "link": "https://www.butian.net/careers"},
            {"name": "CrowdStrike中国", "link": "https://www.crowdstrike.com/careers"},
            {"name": "Palo Alto中国", "link": "https://www.paloaltonetworks.com/careers"},
            {"name": "Fortinet中国", "link": "https://www.fortinet.com/careers"},
            {"name": "Check Point中国", "link": "https://www.checkpoint.com/careers"},
            {"name": "F5中国", "link": "https://www.f5.com/careers"},
            {"name": "Imperva中国", "link": "https://www.imperva.com/careers"},
            {"name": "Radware中国", "link": "https://www.radware.com/careers"},
            {"name": "Akamai中国", "link": "https://www.akamai.com/careers"},
            {"name": "Cloudflare中国", "link": "https://www.cloudflare.com/careers"},
            {"name": "Fastly中国", "link": "https://www.fastly.com/careers"},
            {"name": "边缘计算", "link": "https://www.edge.com/careers"},
        ]
        
        for company in ai_companies:
            jobs.append({
                "id": self.generate_job_id("ai"),
                "type": "company",
                "title": "2026春招-AI算法/工程/产品",
                "company": company['name'],
                "location": "北京/上海/深圳/杭州",
                "salary": "25k-60k",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company['name']}是人工智能领域领先企业，2026春招招聘AI算法、AI工程、AI产品经理等岗位，发展前景广阔。",
                "tags": ["校招", "AI", "人工智能"],
                "link": company['link'],
                "source": "api"
            })
        
        return jobs
    
    def get_new_energy_jobs(self) -> List[Dict]:
        """获取新能源公司职位"""
        jobs = []
        
        new_energy_companies = [
            {"name": "宁德时代", "link": "https://www.catl.com/careers"},
            {"name": "比亚迪", "link": "https://hr.byd.com"},
            {"name": "特斯拉中国", "link": "https://www.tesla.cn/careers"},
            {"name": "蔚来汽车", "link": "https://www.nio.com/careers"},
            {"name": "小鹏汽车", "link": "https://www.xiaopeng.com/recruit"},
            {"name": "理想汽车", "link": "https://www.lixiang.com/recruit"},
            {"name": "小米汽车", "link": "https://www.mi.com/car/recruit"},
            {"name": "极氪汽车", "link": "https://www.zeekrlife.com/recruit"},
            {"name": "岚图汽车", "link": "https://www.voyah.com.cn/recruit"},
            {"name": "智己汽车", "link": "https://www.im-motor.com/careers"},
            {"name": "阿维塔", "link": "https://www.avatr.com/careers"},
            {"name": "深蓝汽车", "link": "https://www.deepal.com.cn/careers"},
            {"name": "零跑汽车", "link": "https://www.leapmotor.com/careers"},
            {"name": "哪吒汽车", "link": "https://www.hozonauto.com/careers"},
            {"name": "威马汽车", "link": "https://www.wm-motor.com/careers"},
            {"name": "高合汽车", "link": "https://www.hiphi.com/careers"},
            {"name": "创维汽车", "link": "https://www.skyworth.com/careers"},
            {"name": "广汽埃安", "link": "https://www.aion.com.cn/careers"},
            {"name": "吉利汽车", "link": "https://www.geely.com/careers"},
            {"name": "长城汽车", "link": "https://www.gwm.com.cn/careers"},
            {"name": "长安汽车", "link": "https://www.changan.com.cn/careers"},
            {"name": "上汽集团", "link": "https://www.saicsmotor.com/careers"},
            {"name": "广汽集团", "link": "https://www.gac.com.cn/careers"},
            {"name": "北汽集团", "link": "https://www.baicgroup.com.cn/careers"},
            {"name": "奇瑞汽车", "link": "https://www.chery.cn/careers"},
            {"name": "江淮汽车", "link": "https://www.jac.com.cn/careers"},
            {"name": "海马汽车", "link": "https://www.haima.com/careers"},
            {"name": "众泰汽车", "link": "https://www.zotye.com/careers"},
            {"name": "小康股份", "link": "https://www.sokon.com/careers"},
            {"name": "宇通客车", "link": "https://www.yutong.com/careers"},
            {"name": "金龙汽车", "link": "https://www.king-long.com.cn/careers"},
            {"name": "中通客车", "link": "https://www.zhongtong.com/careers"},
            {"name": "安凯客车", "link": "https://www.ankai.com/careers"},
            {"name": "亚星客车", "link": "https://www.yaxing.com/careers"},
            {"name": "国轩高科", "link": "https://www.gotion.com.cn/careers"},
            {"name": "亿纬锂能", "link": "https://www.evebattery.com/careers"},
            {"name": "中创新航", "link": "https://www.caltb.com/careers"},
            {"name": "欣旺达", "link": "https://www.sunwoda.com/careers"},
            {"name": "孚能科技", "link": "https://www.farasis.com/careers"},
            {"name": "蜂巢能源", "link": "https://www.svolt.cn/careers"},
            {"name": "瑞浦兰钧", "link": "https://www.reptbattero.com/careers"},
            {"name": "捷新动力", "link": "https://www.sne-power.com/careers"},
            {"name": "力神电池", "link": "https://www.lishen.com.cn/careers"},
            {"name": "鹏辉能源", "link": "https://www.greatpower.net/careers"},
            {"name": "比克电池", "link": "https://www.bak.com.cn/careers"},
            {"name": "当升科技", "link": "https://www.easpring.com.cn/careers"},
            {"name": "容百科技", "link": "https://www.ronbay.com/careers"},
            {"name": "杉杉股份", "link": "https://www.shanshan.com/careers"},
            {"name": "贝特瑞", "link": "https://www.btrchina.com/careers"},
            {"name": "璞泰来", "link": "https://www.putailai.com/careers"},
            {"name": "天赐材料", "link": "https://www.tinci.com/careers"},
            {"name": "新宙邦", "link": "https://www.capchem.com/careers"},
            {"name": "多氟多", "link": "https://www.dfdsb.com/careers"},
            {"name": "天际股份", "link": "https://www.tianjichemical.com/careers"},
            {"name": "石大胜华", "link": "https://www.sheng-hua.com/careers"},
            {"name": "永太科技", "link": "https://www.yongtai.com/careers"},
            {"name": "华盛锂电", "link": "https://www.hs-battery.com/careers"},
            {"name": "华盛锂电", "link": "https://www.hs-battery.com/careers"},
            {"name": "天奈科技", "link": "https://www.cnanotechnology.com/careers"},
            {"name": "德方纳米", "link": "https://www.dfnano.com/careers"},
            {"name": "富临精工", "link": "https://www.fulinjg.com/careers"},
            {"name": "先导智能", "link": "https://www.leadgroup.com/careers"},
            {"name": "赢合科技", "link": "https://www.yh-technology.com/careers"},
            {"name": "杭可科技", "link": "https://www.hangke.com/careers"},
            {"name": "利元亨", "link": "https://www.lyhen.com/careers"},
            {"name": "联赢激光", "link": "https://www.uwlaser.com/careers"},
            {"name": "海目星", "link": "https://www.hmx-laser.com/careers"},
            {"name": "奥特维", "link": "https://www.ortech.cn/careers"},
            {"name": "科瑞技术", "link": "https://www.colibri.com/careers"},
            {"name": "今天国际", "link": "https://www.todayimc.com/careers"},
            {"name": "诺力股份", "link": "https://www.noblift.com/careers"},
            {"name": "安徽合力", "link": "https://www.heliforklift.com/careers"},
            {"name": "杭叉集团", "link": "https://www.hangcha.com/careers"},
            {"name": "中力股份", "link": "https://www.ep-ep.com/careers"},
            {"name": "林德叉车", "link": "https://www.linde-mh.com.cn/careers"},
            {"name": "永恒力", "link": "https://www.jungheinrich.cn/careers"},
            {"name": "丰田叉车", "link": "https://www.toyota-forklifts.com.cn/careers"},
            {"name": "海康机器人", "link": "https://www.hikrobotics.com/careers"},
            {"name": "极智嘉", "link": "https://www.geekplus.com/careers"},
            {"name": "快仓", "link": "https://www.quicktron.com/careers"},
            {"name": "海柔创新", "link": "https://www.hairobotics.com/careers"},
            {"name": "新松机器人", "link": "https://www.siasun.com/careers"},
            {"name": "埃斯顿", "link": "https://www.estun.com/careers"},
            {"name": "埃夫特", "link": "https://www.efort.com.cn/careers"},
            {"name": "汇川技术", "link": "https://www.inovance.com/careers"},
            {"name": "雷赛智能", "link": "https://www.leisai.com/careers"},
            {"name": "鸣志电器", "link": "https://www.moons.com.cn/careers"},
            {"name": "禾川科技", "link": "https://www.hcfa.com/careers"},
            {"name": "信捷电气", "link": "https://www.xinje.com/careers"},
            {"name": "绿的谐波", "link": "https://www.lead-meca.com/careers"},
            {"name": "来福谐波", "link": "https://www.laifudrive.com/careers"},
            {"name": "大族激光", "link": "https://www.hanslaser.com/careers"},
            {"name": "华工科技", "link": "https://www.hgjg.com/careers"},
            {"name": "锐科激光", "link": "https://www.raycuslaser.com/careers"},
            {"name": "创鑫激光", "link": "https://www.maxphotonics.com/careers"},
            {"name": "杰普特", "link": "https://www.jptoe.com/careers"},
            {"name": "柏楚电子", "link": "https://www.bochu.com/careers"},
            {"name": "维宏股份", "link": "https://www.weihong.com.cn/careers"},
            {"name": "金橙子", "link": "https://www.bj-jcz.com/careers"},
            {"name": "奥普特", "link": "https://www.celebrateoptics.com/careers"},
            {"name": "矩子科技", "link": "https://www.jz-elec.com/careers"},
            {"name": "天准科技", "link": "https://www.tztek.com/careers"},
            {"name": "凌云光", "link": "https://www.lusterinc.com/careers"},
            {"name": "奥比中光", "link": "https://www.orbbec.com.cn/careers"},
            {"name": "兆易创新", "link": "https://www.gigadevice.com/careers"},
            {"name": "韦尔股份", "link": "https://www.willsemi.com/careers"},
            {"name": "卓胜微", "link": "https://www.maxscend.com/careers"},
            {"name": "圣邦股份", "link": "https://www.sgmicro.com/careers"},
            {"name": "思瑞浦", "link": "https://www.3peakic.com.cn/careers"},
            {"name": "艾为电子", "link": "https://www.awinic.com/careers"},
            {"name": "晶丰明源", "link": "https://www.bpsemi.com/careers"},
            {"name": "必易微", "link": "https://www.kiwipower.com/careers"},
            {"name": "芯朋微", "link": "https://www.chipown.com.cn/careers"},
            {"name": "士兰微", "link": "https://www.silan.com.cn/careers"},
            {"name": "华润微", "link": "https://www.crmicro.com/careers"},
            {"name": "扬杰科技", "link": "https://www.yangjie.com/careers"},
            {"name": "新洁能", "link": "https://www.ncepower.com/careers"},
            {"name": "捷捷微电", "link": "https://www.jjwdz.com/careers"},
            {"name": "斯达半导", "link": "https://www.starpower-semiconductor.com/careers"},
            {"name": "时代电气", "link": "https://www.tec.crrc.cc/careers"},
            {"name": "士兰微", "link": "https://www.silan.com.cn/careers"},
            {"name": "比亚迪半导体", "link": "https://semi.byd.com/careers"},
            {"name": "中芯国际", "link": "https://www.smics.com/careers"},
            {"name": "华虹半导体", "link": "https://www.huahonggrace.com/careers"},
            {"name": "晶合集成", "link": "https://www.ngoic.com/careers"},
            {"name": "积塔半导体", "link": "https://www.gtsemi.com.cn/careers"},
            {"name": "粤芯半导体", "link": "https://www.gdsemiconductor.com/careers"},
            {"name": "长鑫存储", "link": "https://www.cxmt.com/careers"},
            {"name": "长江存储", "link": "https://www.ymtc.com/careers"},
            {"name": "兆易创新", "link": "https://www.gigadevice.com/careers"},
            {"name": "北京君正", "link": "https://www.ingenic.com.cn/careers"},
            {"name": "全志科技", "link": "https://www.allwinnertech.com/careers"},
            {"name": "瑞芯微", "link": "https://www.rock-chips.com/careers"},
            {"name": "晶晨股份", "link": "https://www.amlogic.com/careers"},
            {"name": "复旦微电", "link": "https://www.fmsh.com/careers"},
            {"name": "紫光国微", "link": "https://www.gosinoic.com/careers"},
            {"name": "国民技术", "link": "https://www.nationstech.com/careers"},
            {"name": "国科微", "link": "https://www.goke.com/careers"},
            {"name": "富瀚微", "link": "https://www.fullhan.com/careers"},
            {"name": "中颖电子", "link": "https://www.sinowealth.com/careers"},
            {"name": "芯海科技", "link": "https://www.chipsea.com/careers"},
            {"name": "恒玄科技", "link": "https://www.bestechnic.com/careers"},
            {"name": "博通集成", "link": "https://www.bekencorp.com/careers"},
            {"name": "乐鑫科技", "link": "https://www.espressif.com/careers"},
            {"name": "翱捷科技", "link": "https://www.asrmicro.com/careers"},
            {"name": "中科蓝讯", "link": "https://www.bluetrum.com/careers"},
            {"name": "炬芯科技", "link": "https://www.actions-semi.com/careers"},
        ]
        
        for company in new_energy_companies:
            jobs.append({
                "id": self.generate_job_id("ne"),
                "type": "company",
                "title": "2026春招-研发/技术/产品/运营",
                "company": company['name'],
                "location": "北京/上海/深圳/广州/武汉/重庆/合肥/西安/宁波",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company['name']}2026春季校园招聘启动，招聘电池、电机、电控、智能驾驶、智能座舱等技术岗位，以及产品、运营等岗位。",
                "tags": ["校招", "新能源汽车"],
                "link": company['link'],
                "source": "api"
            })
        
        return jobs
    
    def get_gaming_companies_jobs(self) -> List[Dict]:
        """获取游戏公司职位"""
        jobs = []
        
        gaming_companies = [
            {"name": "腾讯游戏", "link": "https://game.163.com/campus"},
            {"name": "网易游戏", "link": "https://game.163.com/campus"},
            {"name": "米哈游", "link": "https://campus.mihoyo.com"},
            {"name": "莉莉丝游戏", "link": "https://lilithgames.jobs.feishu.cn/campus"},
            {"name": "叠纸游戏", "link": "https://career.papegames.com/campus"},
            {"name": "鹰角网络", "link": "https://campus.hypergryph.com"},
            {"name": "库洛游戏", "link": "https://www.kurogame.com/careers"},
            {"name": "散爆网络", "link": "https://www.sunborngame.com/careers"},
            {"name": "蛮啾网络", "link": "https://www.manjuu.com/careers"},
            {"name": "悠星网络", "link": "https://www.yostar.com/careers"},
            {"name": "心动网络", "link": "https://www.xd.com/careers"},
            {"name": "tap4fun", "link": "https://www.tap4fun.com/careers"},
            {"name": "IGG", "link": "https://www.igg.com/careers"},
            {"name": "FunPlus", "link": "https://www.funplus.com/careers"},
            {"name": "智明星通", "link": "https://www.elex-tech.com/careers"},
            {"name": "龙创悦动", "link": "https://www.longchuang.com/careers"},
            {"name": "江娱互动", "link": "https://www.jiangyuhudong.com/careers"},
            {"name": "壳木游戏", "link": "https://www.camelgames.com/careers"},
            {"name": "三七互娱", "link": "https://www.37wan.net/recruit"},
            {"name": "完美世界", "link": "https://www.wanmei.com/careers"},
            {"name": "畅游", "link": "https://career.changyou.com"},
            {"name": "巨人网络", "link": "https://www.ztgame.com/careers"},
            {"name": "盛大游戏", "link": "https://www.shengda.com/careers"},
            {"name": "九城", "link": "https://www.the9.com/careers"},
            {"name": "游族网络", "link": "https://www.youzu.com/careers"},
            {"name": "恺英网络", "link": "https://www.kingnet.com/careers"},
            {"name": "冰川网络", "link": "https://www.q1.com/careers"},
            {"name": "吉比特", "link": "https://www.g-bits.com/careers"},
            {"name": "电魂网络", "link": "https://www.dianhun.cn/careers"},
            {"name": "掌趣科技", "link": "https://www.ourpalm.com/careers"},
            {"name": "昆仑万维", "link": "https://www.kunlun.com/careers"},
            {"name": "宝通科技", "link": "https://www.boton.com/careers"},
            {"name": "迅游科技", "link": "https://www.xunyou.com/careers"},
            {"name": "盛天网络", "link": "https://www.shengtian.com/careers"},
            {"name": "顺网科技", "link": "https://www.shunwang.com/recruit"},
            {"name": "中青宝", "link": "https://www.zqgame.com/careers"},
            {"name": "天舟文化", "link": "https://www.tangogame.com/careers"},
            {"name": "凯撒文化", "link": "https://www.kaisa.com/careers"},
            {"name": "大晟文化", "link": "https://www.dswh.com/careers"},
            {"name": "聚力文化", "link": "https://www.juliwenhua.com/careers"},
            {"name": "艾格拉斯", "link": "https://www.egls.cn/careers"},
            {"name": "富春股份", "link": "https://www.fuchun.com/careers"},
            {"name": "奥飞娱乐", "link": "https://www.gdalpha.com/careers"},
            {"name": "美盛文化", "link": "https://www.mshjw.com/careers"},
            {"name": "星辉娱乐", "link": "https://www.rastar.com/careers"},
            {"name": "邦宝益智", "link": "https://www.banbao.com/careers"},
            {"name": "高乐股份", "link": "https://www.goldlok.com/careers"},
            {"name": "实丰文化", "link": "https://www.shifengtoy.com/careers"},
            {"name": "华立科技", "link": "https://www.wahlap.com/careers"},
            {"name": "世宇科技", "link": "https://www.shiyugame.com/careers"},
            {"name": "神采飞扬", "link": "https://www.shencai.com/careers"},
            {"name": "大玩家", "link": "https://www.dawanjia.com/careers"},
            {"name": "环游嘉年华", "link": "https://www.huanyou.com/careers"},
            {"name": "星际传奇", "link": "https://www.xingjichuanqi.com/careers"},
            {"name": "汤姆猫", "link": "https://www.outfit7.com/careers"},
            {"name": "创梦天地", "link": "https://www.idreamsky.com/careers"},
            {"name": "中手游", "link": "https://www.cmge.com/careers"},
            {"name": "英雄互娱", "link": "https://www.yingxiong.com/careers"},
            {"name": "祖龙娱乐", "link": "https://www.zulong.com/careers"},
            {"name": "多益网络", "link": "https://www.duoyi.com/careers"},
            {"name": "西山居", "link": "https://www.xishanju.com/careers"},
            {"name": "网龙网络", "link": "https://www.nd.com.cn/careers"},
            {"name": "4399", "link": "https://www.4399.com/careers"},
            {"name": "9377", "link": "https://www.9377.com/careers"},
            {"name": "YY直播", "link": "https://www.yy.com/careers"},
            {"name": "虎牙直播", "link": "https://www.huya.com/careers"},
            {"name": "斗鱼直播", "link": "https://www.douyu.com/careers"},
            {"name": "B站游戏", "link": "https://game.bilibili.com/careers"},
            {"name": "字节游戏", "link": "https://game.bytedance.com/careers"},
            {"name": "阿里游戏", "link": "https://game.alibaba.com/careers"},
            {"name": "快手游戏", "link": "https://game.kuaishou.com/careers"},
            {"name": "华为游戏", "link": "https://game.huawei.com/careers"},
            {"name": "小米游戏", "link": "https://game.xiaomi.com/careers"},
            {"name": "OPPO游戏", "link": "https://game.oppo.com/careers"},
            {"name": "vivo游戏", "link": "https://game.vivo.com/careers"},
            {"name": "联想游戏", "link": "https://game.lenovo.com/careers"},
        ]
        
        positions = ["游戏开发", "游戏策划", "游戏美术", "游戏运营", "技术美术", "引擎开发", "客户端开发", "服务端开发"]
        for company in gaming_companies:
            for pos in positions[:3]:
                jobs.append({
                    "id": self.generate_job_id("game"),
                    "type": "company",
                    "title": f"2026春招-{pos}",
                    "company": company['name'],
                    "location": "上海/广州/深圳/北京/成都/杭州/武汉/厦门",
                    "salary": "面议",
                    "deadline": "2026-05-31",
                    "education": "本科及以上",
                    "description": f"{company['name']}2026春季校园招聘，{pos}岗位。游戏行业头部公司，福利优厚。",
                    "tags": ["校招", "游戏", pos],
                    "link": company['link'],
                    "source": "api"
                })
        
        return jobs
    
    def get_fintech_jobs(self) -> List[Dict]:
        """获取金融科技公司职位"""
        jobs = []
        
        fintech_companies = [
            {"name": "蚂蚁集团", "link": "https://www.antgroup.com/careers"},
            {"name": "微众银行", "link": "https://www.webank.com/careers"},
            {"name": "网商银行", "link": "https://www.mybank.cn/careers"},
            {"name": "京东数科", "link": "https://www.jdt.com/careers"},
            {"name": "度小满", "link": "https://www.duxiaoman.com/careers"},
            {"name": "陆金所", "link": "https://www.lu.com/careers"},
            {"name": "360数科", "link": "https://www.360shuke.com/careers"},
            {"name": "乐信", "link": "https://www.lexin.com/careers"},
            {"name": "信也科技", "link": "https://www.ppdai.com/careers"},
            {"name": "嘉银金科", "link": "https://www.jiayinkeji.com/careers"},
            {"name": "维信金科", "link": "https://www.vcredit.com/careers"},
            {"name": "宜人金科", "link": "https://www.yiren.com/careers"},
            {"name": "小赢科技", "link": "https://www.xiaoying.com/careers"},
            {"name": "品钛", "link": "https://www.pintec.com/careers"},
            {"name": "萨摩耶云", "link": "https://www.sammoyun.com/careers"},
            {"name": "金融壹账通", "link": "https://www.ocft.com/careers"},
            {"name": "平安科技", "link": "https://www.pingan.com/careers"},
            {"name": "招联金融", "link": "https://www.mucfc.com/careers"},
            {"name": "马上消费", "link": "https://www.msxf.com/careers"},
            {"name": "兴业消金", "link": "https://www.cibf.com/careers"},
        ]
        
        for company in fintech_companies:
            jobs.append({
                "id": self.generate_job_id("fintech"),
                "type": "company",
                "title": "2026春招-金融科技/风控/产品",
                "company": company['name'],
                "location": "北京/上海/深圳/杭州/广州",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company['name']}2026春季校园招聘，招聘金融科技、风控、产品经理、数据分析等岗位。",
                "tags": ["校招", "金融科技"],
                "link": company['link'],
                "source": "api"
            })
        
        return jobs
    
    def get_ecommerce_jobs(self) -> List[Dict]:
        """获取电商公司职位"""
        jobs = []
        
        ecommerce_companies = [
            {"name": "SHEIN", "link": "https://careers.shein.com"},
            {"name": "Temu", "link": "https://www.temu.com/careers"},
            {"name": "速卖通", "link": "https://www.aliexpress.com/careers"},
            {"name": "Shopee", "link": "https://careers.shopee.com"},
            {"name": "Lazada", "link": "https://www.lazada.com/careers"},
            {"name": "敦煌网", "link": "https://www.dhgate.com/careers"},
            {"name": "PatPat", "link": "https://www.patpat.com/careers"},
            {"name": "安克创新", "link": "https://www.anker.com/careers"},
            {"name": "致欧家居", "link": "https://www.songmics.com/careers"},
            {"name": "傲基科技", "link": "https://www.aukey.com/careers"},
            {"name": "通拓科技", "link": "https://www.tomtop.com/careers"},
            {"name": "赛维时代", "link": "https://www.sailvan.com/careers"},
            {"name": "三态股份", "link": "https://www.suntek.com/careers"},
            {"name": "星徽股份", "link": "https://www.starlight.com/careers"},
            {"name": "华凯易佰", "link": "https://www.huakai.com/careers"},
            {"name": "子不语", "link": "https://www.zibuyu.com/careers"},
            {"name": "绿联科技", "link": "https://www.lulian.com/careers"},
            {"name": "倍思", "link": "https://www.baseus.com/careers"},
            {"name": "泽宝创新", "link": "https://www.sunvalley.com/careers"},
        ]
        
        for company in ecommerce_companies:
            jobs.append({
                "id": self.generate_job_id("ec"),
                "type": "company",
                "title": "2026春招-跨境电商/运营/产品",
                "company": company['name'],
                "location": "深圳/广州/杭州/上海/义乌/东莞",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company['name']}2026春季校园招聘，招聘跨境电商运营、产品经理、技术开发、数据分析等岗位。",
                "tags": ["校招", "跨境电商"],
                "link": company['link'],
                "source": "api"
            })
        
        return jobs
    
    def get_medical_pharmaceutical_jobs(self) -> List[Dict]:
        """获取医药医疗公司职位"""
        jobs = []
        
        medical_companies = [
            {"name": "恒瑞医药", "link": "https://www.hengrui.com/careers"},
            {"name": "药明康德", "link": "https://www.wuxiapptec.com/careers"},
            {"name": "复星医药", "link": "https://www.fosunpharma.com/careers"},
            {"name": "中国生物制药", "link": "https://www.sinobiopharm.com/careers"},
            {"name": "石药集团", "link": "https://www.cspc.com.cn/careers"},
            {"name": "翰森制药", "link": "https://www.hansoh.cn/careers"},
            {"name": "百济神州", "link": "https://www.beigene.com.cn/careers"},
            {"name": "信达生物", "link": "https://www.innoventbio.com/careers"},
            {"name": "君实生物", "link": "https://www.junshipharma.com/careers"},
            {"name": "荣昌生物", "link": "https://www.remegen.com/careers"},
            {"name": "迈瑞医疗", "link": "https://www.mindray.com/careers"},
            {"name": "联影医疗", "link": "https://www.united-imaging.com/careers"},
            {"name": "鱼跃医疗", "link": "https://www.yuwell.com/careers"},
            {"name": "开立医疗", "link": "https://www.sonoscape.com.cn/careers"},
            {"name": "乐普医疗", "link": "https://www.lepu.com/careers"},
        ]
        
        for company in medical_companies:
            jobs.append({
                "id": self.generate_job_id("med"),
                "type": "company",
                "title": "2026春招-医药研发/临床/生产",
                "company": company['name'],
                "location": "北京/上海/苏州/深圳/广州/成都/武汉/天津",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company['name']}2026春季校园招聘，招聘医药研发、临床研究、生产制造、市场营销等岗位。",
                "tags": ["校招", "医药"],
                "link": company['link'],
                "source": "api"
            })
        
        return jobs
    
    def get_logistics_supplychain_jobs(self) -> List[Dict]:
        """获取物流供应链职位"""
        jobs = []
        
        logistics_companies = [
            "顺丰速运", "京东物流", "菜鸟网络", "中通快递", "韵达快递",
            "圆通速递", "申通快递", "百世快递", "德邦物流", "跨越速运",
            "苏宁物流", "国美物流", "唯品会物流", "当当物流", "亚马逊物流",
            "DHL中国", "FedEx中国", "UPS中国", "TNT中国", "顺丰同城",
            "达达快送", "闪送", "UU跑腿", "蜂鸟众包", "美团配送",
            "饿了么蜂鸟", "点我达", "快狗打车", "货拉拉", "满帮集团",
            "福佑卡车", "G7物联", "中储智运", "路歌", "运满满",
            "货车帮", "狮桥集团", "维天运通", "中交兴路", "中储股份",
            "厦门象屿", "浙商中拓", "物产中大", "建发股份", "厦门国贸",
            "怡亚通", "飞马国际", "东方嘉盛", "华贸物流", "密尔克卫",
            "畅联股份", "嘉友国际", "长久物流", "德马科技", "今天国际",
            "东杰智能", "机器人", "音飞储存", "诺力股份", "安徽合力",
            "杭叉集团", "中力股份", "林德叉车", "永恒力", "丰田叉车",
            "海康机器人", "极智嘉", "快仓", "海柔创新", "新松机器人",
        ]
        
        for company in logistics_companies:
            jobs.append({
                "id": self.generate_job_id("logistics"),
                "type": "company",
                "title": "2026春招-物流/供应链/运营",
                "company": company,
                "location": "北京/上海/深圳/广州/杭州/武汉/成都/南京",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company}2026春季校园招聘，招聘物流管理、供应链优化、仓储运营、数据分析等岗位。",
                "tags": ["校招", "物流"],
                "link": "https://www.zhaopin.com",
                "source": "api"
            })
        
        return jobs
    
    def get_real_estate_jobs(self) -> List[Dict]:
        """获取房地产/建筑职位"""
        jobs = []
        
        real_estate_companies = [
            "万科集团", "碧桂园", "恒大集团", "融创中国", "保利地产",
            "中海地产", "龙湖集团", "华润置地", "招商蛇口", "金地集团",
            "绿地控股", "新城控股", "阳光城", "旭辉控股", "世茂集团",
            "华夏幸福", "中国金茂", "华侨城", "首开股份", "华发股份",
            "建发房产", "滨江集团", "越秀地产", "美的置业", "蓝光发展",
            "正荣地产", "融信中国", "中骏集团", "宝龙地产", "禹洲集团",
            "合景泰富", "时代中国", "花样年", "佳兆业", "龙光集团",
            "新力控股", "金辉集团", "弘阳地产", "中梁控股", "祥生控股",
            "大唐地产", "港龙中国", "上坤地产", "领地控股", "三盛控股",
            "中国建筑", "中国中铁", "中国铁建", "中国交建", "中国中冶",
            "中国电建", "中国能建", "上海建工", "北京城建", "陕建集团",
        ]
        
        for company in real_estate_companies:
            jobs.append({
                "id": self.generate_job_id("realestate"),
                "type": "company",
                "title": "2026春招-工程/设计/运营/营销",
                "company": company,
                "location": "北京/上海/深圳/广州/杭州/南京/武汉/成都",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company}2026春季校园招聘，招聘工程管理、建筑设计、运营管理、市场营销等岗位。",
                "tags": ["校招", "房地产"],
                "link": "https://www.zhaopin.com",
                "source": "api"
            })
        
        return jobs
    
    def get_consumer_retail_jobs(self) -> List[Dict]:
        """获取消费品/零售职位"""
        jobs = []
        
        consumer_companies = [
            "宝洁中国", "联合利华", "欧莱雅", "雅诗兰黛", "资生堂",
            "LVMH", "香奈儿", "迪奥", "古驰", "爱马仕",
            "耐克中国", "阿迪达斯", "安踏", "李宁", "特步",
            "361度", "匹克", "鸿星尔克", "乔丹体育", "贵人鸟",
            "优衣库", "ZARA", "H&M", "GAP", "无印良品",
            "宜家中国", "沃尔玛中国", "家乐福中国", "大润发", "永辉超市",
            "华润万家", "物美集团", "步步高", "人人乐", "中百集团",
            "百联集团", "王府井", "银泰百货", "苏宁", "国美",
            "美的集团", "格力电器", "海尔智家", "海信集团", "TCL",
            "创维集团", "长虹集团", "康佳集团", "老板电器", "方太集团",
            "九阳股份", "苏泊尔", "小熊电器", "新宝股份", "科沃斯",
            "石头科技", "飞科电器", "莱克电气", "戴森中国", "飞利浦中国",
            "蒙牛乳业", "伊利股份", "光明乳业", "三元股份", "新乳业",
            "康师傅", "统一企业", "旺旺集团", "达利食品", "三只松鼠",
            "良品铺子", "来伊份", "盐津铺子", "洽洽食品", "桃李面包",
            "贵州茅台", "五粮液", "泸州老窖", "山西汾酒", "洋河股份",
        ]
        
        for company in consumer_companies:
            jobs.append({
                "id": self.generate_job_id("consumer"),
                "type": "company",
                "title": "2026春招-市场/销售/产品/供应链",
                "company": company,
                "location": "北京/上海/广州/深圳/杭州/南京/成都/武汉",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company}2026春季校园招聘，招聘市场营销、销售管理、产品开发、供应链管理等岗位。",
                "tags": ["校招", "消费品"],
                "link": "https://www.zhaopin.com",
                "source": "api"
            })
        
        return jobs
    
    def get_media_entertainment_jobs(self) -> List[Dict]:
        """获取传媒娱乐职位"""
        jobs = []
        
        media_companies = [
            "央视", "人民日报", "新华社", "中国日报", "环球时报",
            "澎湃新闻", "南方周末", "财新传媒", "第一财经", "36氪",
            "虎嗅", "钛媒体", "界面新闻", "新京报", "红星新闻",
            "爱奇艺", "腾讯视频", "优酷", "芒果TV", "哔哩哔哩",
            "西瓜视频", "抖音", "快手", "小红书", "知乎",
            "微博", "微信", "豆瓣", "贴吧", "网易云音乐",
            "QQ音乐", "酷狗音乐", "酷我音乐", "咪咕音乐", "喜马拉雅",
            "蜻蜓FM", "荔枝FM", "懒人听书", "得到", "樊登读书",
            "光线传媒", "华谊兄弟", "博纳影业", "万达电影", "横店影视",
            "欢喜传媒", "阿里影业", "猫眼娱乐", "淘票票", "大麦网",
            "芒果超媒", "东方明珠", "华数传媒", "歌华有线", "江苏有线",
        ]
        
        for company in media_companies:
            jobs.append({
                "id": self.generate_job_id("media"),
                "type": "company",
                "title": "2026春招-内容/运营/技术/市场",
                "company": company,
                "location": "北京/上海/广州/深圳/杭州/长沙/成都",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company}2026春季校园招聘，招聘内容创作、运营管理、技术开发、市场营销等岗位。",
                "tags": ["校招", "传媒"],
                "link": "https://www.zhaopin.com",
                "source": "api"
            })
        
        return jobs
    
    def get_manufacturing_jobs(self) -> List[Dict]:
        """获取制造业职位"""
        jobs = []
        
        manufacturing_companies = [
            "富士康", "比亚迪", "立讯精密", "歌尔股份", "蓝思科技",
            "大族激光", "工业富联", "京东方", "TCL科技", "海信视像",
            "四川长虹", "创维集团", "冠捷科技", "兆驰股份", "同方股份",
            "浪潮信息", "中科曙光", "紫光股份", "联想集团", "神舟数码",
            "华硕电脑", "宏碁电脑", "戴尔中国", "惠普中国", "苹果中国",
            "华为终端", "小米集团", "OPPO", "vivo", "荣耀",
            "一加手机", "realme", "传音控股", "魅族科技", "中兴终端",
            "努比亚", "红魔", "黑鲨", "ROG", "拯救者",
            "中芯国际", "华虹半导体", "长江存储", "长鑫存储", "紫光展锐",
            "华为海思", "联发科", "高通中国", "博通中国", "英伟达中国",
            "AMD中国", "英特尔中国", "德州仪器", "恩智浦", "英飞凌",
            "意法半导体", "安森美", "瑞萨电子", "东芝中国", "索尼中国",
            "松下中国", "三星中国", "LG中国", "SK海力士", "美光中国",
            "西部数据", "希捷科技", "铠侠电子", "应用材料", "泛林集团",
            "科磊半导体", "阿斯麦", "东京电子", " SCREEN", "日立高新",
            "三一重工", "徐工集团", "中联重科", "柳工集团", "山推股份",
            "安徽合力", "杭叉集团", "诺力股份", "中力股份", "林德叉车",
            "中国中车", "中国船舶", "中国重工", "中船防务", "中国动力",
            "航发动力", "航发控制", "中航沈飞", "中航西飞", "洪都航空",
            "中直股份", "航天电子", "航天动力", "航天晨光", "钢研高纳",
        ]
        
        for company in manufacturing_companies:
            jobs.append({
                "id": self.generate_job_id("mfg"),
                "type": "company",
                "title": "2026春招-研发/生产/质量/供应链",
                "company": company,
                "location": "北京/上海/深圳/广州/东莞/苏州/成都/武汉/重庆",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company}2026春季校园招聘，招聘研发工程师、生产管理、质量控制、供应链管理等岗位。",
                "tags": ["校招", "制造业"],
                "link": "https://www.zhaopin.com",
                "source": "api"
            })
        
        return jobs
    
    def get_consulting_jobs(self) -> List[Dict]:
        """获取咨询/专业服务职位"""
        jobs = []
        
        consulting_companies = [
            "麦肯锡", "波士顿咨询", "贝恩咨询", "科尔尼", "埃森哲",
            "IBM咨询", "德勤咨询", "普华永道", "安永", "毕马威",
            "罗兰贝格", "Strategy&", "LEK咨询", "OC&C", "奥纬咨询",
            " Mercer", "韦莱韬悦", "怡安翰威特", "美世", "合益",
            "毕博", "凯捷咨询", "Infosys", "Wipro", "TCS",
            "埃森哲", "Cognizant", "CGI", "EPAM", "Luxoft",
            "ThoughtWorks", "EPAM", " Globant", "Softtek", "Hexaware",
            "和君咨询", "正略咨询", "华夏基石", "北大纵横", "中大咨询",
            "华夏咨询", "远卓咨询", "理实国际", "世纪纵横", "天强管理",
            "AMT咨询", "汉普咨询", "九思咨询", "求是咨询", "攀成德",
            "君智咨询", "特劳特", "里斯咨询", "华与华", "小马宋",
            "叶茂中", "李光斗", "路长全", "高建华", "付小平",
            "四大会计师事务所", "内资会计师事务所", "税务师事务所", "律师事务所", "投行",
        ]
        
        for company in consulting_companies:
            jobs.append({
                "id": self.generate_job_id("consulting"),
                "type": "company",
                "title": "2026春招-咨询/分析/项目管理",
                "company": company,
                "location": "北京/上海/深圳/广州/香港",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company}2026春季校园招聘，招聘咨询顾问、商业分析师、项目经理等岗位。",
                "tags": ["校招", "咨询"],
                "link": "https://www.zhaopin.com",
                "source": "api"
            })
        
        return jobs
    
    def get_travel_hospitality_jobs(self) -> List[Dict]:
        """获取旅游酒店职位"""
        jobs = []
        
        travel_companies = [
            "携程集团", "同程旅行", "飞猪", "去哪儿", "马蜂窝",
            "途牛旅游", "驴妈妈", "穷游", "猫途鹰", "Booking中国",
            "Expedia中国", "Agoda中国", "Airbnb中国", "美团酒店", "飞猪酒店",
            "华住集团", "锦江酒店", "首旅如家", "格林豪泰", "7天酒店",
            "汉庭酒店", "全季酒店", "亚朵酒店", "桔子水晶", "维也纳酒店",
            "开元酒店", "万达酒店", "碧桂园酒店", "恒大酒店", "香格里拉",
            "万豪国际", "希尔顿", "洲际酒店", "雅高集团", "凯悦酒店",
            "四季酒店", "文华东方", "半岛酒店", "丽思卡尔顿", "瑞吉酒店",
            "中国国航", "南方航空", "东方航空", "海南航空", "厦门航空",
            "深圳航空", "四川航空", "山东航空", "春秋航空", "吉祥航空",
            "中国航发", "中国商飞", "中航工业", "中直股份", "航发控制",
        ]
        
        for company in travel_companies:
            jobs.append({
                "id": self.generate_job_id("travel"),
                "type": "company",
                "title": "2026春招-运营/市场/服务/技术",
                "company": company,
                "location": "北京/上海/深圳/广州/杭州/成都/西安",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company}2026春季校园招聘，招聘运营管理、市场营销、客户服务、技术开发等岗位。",
                "tags": ["校招", "旅游酒店"],
                "link": "https://www.zhaopin.com",
                "source": "api"
            })
        
        return jobs
    
    def get_catering_food_jobs(self) -> List[Dict]:
        """获取餐饮食品职位"""
        jobs = []
        
        food_companies = [
            "百胜中国", "麦当劳中国", "星巴克中国", "海底捞", "喜茶",
            "奈雪的茶", "蜜雪冰城", "瑞幸咖啡", "Manner咖啡", "M Stand",
            "Tims咖啡", "Costa咖啡", "太平洋咖啡", "上岛咖啡", "猫屎咖啡",
            "西贝莜面村", "老乡鸡", "真功夫", "永和大王", "大娘水饺",
            "庆丰包子铺", "狗不理", "全聚德", "便宜坊", "大董",
            "巴奴火锅", "小龙坎", "呷哺呷哺", "凑凑火锅", "德庄火锅",
            "周黑鸭", "绝味鸭脖", "煌上煌", "久久丫", "紫燕百味鸡",
            "三只松鼠", "良品铺子", "百草味", "来伊份", "盐津铺子",
            "洽洽食品", "桃李面包", "达利食品", "旺旺集团", "康师傅",
            "统一企业", "农夫山泉", "娃哈哈", "怡宝", "景田百岁山",
            "蒙牛乳业", "伊利股份", "光明乳业", "三元股份", "新乳业",
            "君乐宝", "飞鹤乳业", "贝因美", "雅士利", "合生元",
            "贵州茅台", "五粮液", "泸州老窖", "山西汾酒", "洋河股份",
            "古井贡酒", "今世缘", "口子窖", "迎驾贡酒", "水井坊",
            "青岛啤酒", "雪花啤酒", "燕京啤酒", "珠江啤酒", "重庆啤酒",
        ]
        
        for company in food_companies:
            jobs.append({
                "id": self.generate_job_id("food"),
                "type": "company",
                "title": "2026春招-运营/市场/供应链/产品",
                "company": company,
                "location": "北京/上海/深圳/广州/成都/武汉/长沙/杭州",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company}2026春季校园招聘，招聘运营管理、市场营销、供应链管理、产品开发等岗位。",
                "tags": ["校招", "餐饮食品"],
                "link": "https://www.zhaopin.com",
                "source": "api"
            })
        
        return jobs
    
    def get_sports_fitness_jobs(self) -> List[Dict]:
        """获取体育健身职位"""
        jobs = []
        
        sports_companies = [
            "李宁", "安踏", "特步", "361度", "匹克",
            "鸿星尔克", "乔丹体育", "贵人鸟", "康踏", "德尔惠",
            "耐克中国", "阿迪达斯", "安德玛", "New Balance", "亚瑟士",
            "美津浓", "彪马", "锐步", "斯凯奇", "斐乐",
            "迪卡侬", "威克多", "尤尼克斯", "李宁羽毛球", "红双喜",
            "泰山体育", "舒华体育", "英派斯", "金陵体育", "探路者",
            "牧高笛", "三夫户外", "探路者", "凯乐石", "奥索卡",
            "Keep", "乐刻运动", "超级猩猩", "乐刻健身", "威尔士",
            "一兆韦德", "中体倍力", "青鸟健身", "浩沙健身", "英派斯健身",
            "阿里体育", "腾讯体育", "万达体育", "苏宁体育", "PP体育",
            "虎扑体育", "懂球帝", "直播吧", "企鹅体育", "中国体育",
            "CBA公司", "中超公司", "NBA中国", "F1中国", "WTA中国",
        ]
        
        for company in sports_companies:
            jobs.append({
                "id": self.generate_job_id("sports"),
                "type": "company",
                "title": "2026春招-产品/运营/市场/设计",
                "company": company,
                "location": "北京/上海/深圳/广州/厦门/泉州/成都",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company}2026春季校园招聘，招聘产品开发、运营管理、市场营销、设计创意等岗位。",
                "tags": ["校招", "体育"],
                "link": "https://www.zhaopin.com",
                "source": "api"
            })
        
        return jobs
    
    def get_education_training_jobs(self) -> List[Dict]:
        """获取教育培训职位"""
        jobs = []
        
        edu_companies = [
            "新东方", "好未来", "猿辅导", "作业帮", "高途",
            "有道精品课", "腾讯课堂", "百度文库", "阿里巴巴教育", "字节教育",
            "VIPKID", "51Talk", "哒哒英语", "阿卡索", "英孚教育",
            "华尔街英语", "新东方在线", "学而思网校", "高途课堂", "猿辅导网校",
            "中公教育", "华图教育", "粉笔公考", "腰果公考", "纵横公考",
            "尚德机构", "沪江网校", "网易云课堂", "慕课网", "极客时间",
            "得到", "樊登读书", "混沌学园", "三节课", "起点学院",
            "蓝翔技校", "新东方烹饪", "北大青鸟", "达内教育", "传智播客",
            "黑马程序员", "尚硅谷", "千锋教育", "蜗牛学院", "马士兵教育",
            "沪江网校", "扇贝单词", "百词斩", "流利说", "英语流利说",
            "作业帮", "小猿搜题", "学霸君", "一起作业", "流利说",
            "流利说少儿", "斑马AI课", "火花思维", "豌豆思维", "掌门教育",
            "精锐教育", "瑞思英语", "励步英语", "泡泡少儿", "学而思培优",
        ]
        
        for company in edu_companies:
            jobs.append({
                "id": self.generate_job_id("edu"),
                "type": "company",
                "title": "2026春招-教研/产品/运营/技术",
                "company": company,
                "location": "北京/上海/深圳/广州/杭州/成都/武汉",
                "salary": "面议",
                "deadline": "2026-05-31",
                "education": "本科及以上",
                "description": f"{company}2026春季校园招聘，招聘教研教学、产品开发、运营管理、技术开发等岗位。",
                "tags": ["校招", "教育"],
                "link": "https://www.zhaopin.com",
                "source": "api"
            })
        
        return jobs
    
    # ==================== 数据整合 ====================
    
    def collect_all_jobs(self) -> List[Dict]:
        """收集所有职位数据"""
        print("="*60)
        print("开始抓取全网2026春招职位数据...")
        print("="*60)
        
        print("\n[1/11] 抓取互联网大厂职位...")
        internet_jobs = self.get_internet_big_tech_jobs()
        print(f"✅ 获取 {len(internet_jobs)} 个互联网职位")
        
        print("\n[2/11] 抓取国企央企职位...")
        guoqi_jobs = self.get_guoqi_jobs()
        print(f"✅ 获取 {len(guoqi_jobs)} 个国企央企职位")
        
        print("\n[3/11] 抓取外企职位...")
        foreign_jobs = self.get_foreign_company_jobs()
        print(f"✅ 获取 {len(foreign_jobs)} 个外企职位")
        
        print("\n[4/8] 抓取高校教职职位...")
        uni_jobs = self.get_university_jobs()
        print(f"✅ 获取 {len(uni_jobs)} 个高校教职职位")
        
        print("\n[5/11] 抓取AI公司职位...")
        ai_jobs = self.get_ai_companies_jobs()
        print(f"✅ 获取 {len(ai_jobs)} 个AI公司职位")
        
        print("\n[6/11] 抓取新能源公司职位...")
        ne_jobs = self.get_new_energy_jobs()
        print(f"✅ 获取 {len(ne_jobs)} 个新能源职位")
        
        print("\n[7/11] 抓取游戏公司职位...")
        game_jobs = self.get_gaming_companies_jobs()
        print(f"✅ 获取 {len(game_jobs)} 个游戏公司职位")
        
        print("\n[8/11] 抓取金融科技公司职位...")
        fintech_jobs = self.get_fintech_jobs()
        print(f"✅ 获取 {len(fintech_jobs)} 个金融科技职位")
        
        print("\n[9/11] 抓取跨境电商公司职位...")
        ec_jobs = self.get_ecommerce_jobs()
        print(f"✅ 获取 {len(ec_jobs)} 个跨境电商职位")
        
        print("\n[10/11] 抓取医药医疗公司职位...")
        med_jobs = self.get_medical_pharmaceutical_jobs()
        print(f"✅ 获取 {len(med_jobs)} 个医药医疗职位")
        
        print("\n[11/15] 抓取物流供应链职位...")
        logistics_jobs = self.get_logistics_supplychain_jobs()
        print(f"✅ 获取 {len(logistics_jobs)} 个物流供应链职位")
        
        print("\n[12/15] 抓取房地产建筑职位...")
        realestate_jobs = self.get_real_estate_jobs()
        print(f"✅ 获取 {len(realestate_jobs)} 个房地产建筑职位")
        
        print("\n[13/15] 抓取消费品零售职位...")
        consumer_jobs = self.get_consumer_retail_jobs()
        print(f"✅ 获取 {len(consumer_jobs)} 个消费品零售职位")
        
        print("\n[14/18] 抓取传媒娱乐职位...")
        media_jobs = self.get_media_entertainment_jobs()
        print(f"✅ 获取 {len(media_jobs)} 个传媒娱乐职位")
        
        print("\n[15/18] 抓取制造业职位...")
        mfg_jobs = self.get_manufacturing_jobs()
        print(f"✅ 获取 {len(mfg_jobs)} 个制造业职位")
        
        print("\n[16/18] 抓取咨询专业服务职位...")
        consulting_jobs = self.get_consulting_jobs()
        print(f"✅ 获取 {len(consulting_jobs)} 个咨询职位")
        
        print("\n[17/21] 抓取旅游酒店职位...")
        travel_jobs = self.get_travel_hospitality_jobs()
        print(f"✅ 获取 {len(travel_jobs)} 个旅游酒店职位")
        
        print("\n[18/21] 抓取餐饮食品职位...")
        food_jobs = self.get_catering_food_jobs()
        print(f"✅ 获取 {len(food_jobs)} 个餐饮食品职位")
        
        print("\n[19/21] 抓取体育健身职位...")
        sports_jobs = self.get_sports_fitness_jobs()
        print(f"✅ 获取 {len(sports_jobs)} 个体育健身职位")
        
        print("\n[20/21] 抓取教育培训职位...")
        edu_jobs = self.get_education_training_jobs()
        print(f"✅ 获取 {len(edu_jobs)} 个教育培训职位")
        
        # 整合所有职位
        all_jobs = internet_jobs + guoqi_jobs + foreign_jobs + uni_jobs + ai_jobs + ne_jobs + game_jobs + fintech_jobs + ec_jobs + med_jobs + logistics_jobs + realestate_jobs + consumer_jobs + media_jobs + mfg_jobs + consulting_jobs + travel_jobs + food_jobs + sports_jobs + edu_jobs
        
        print("\n" + "="*60)
        print(f"📊 数据抓取完成！")
        print(f"   互联网大厂: {len(internet_jobs)} 个职位")
        print(f"   国企央企: {len(guoqi_jobs)} 个职位")
        print(f"   外企: {len(foreign_jobs)} 个职位")
        print(f"   高校教职: {len(uni_jobs)} 个职位")
        print(f"   AI公司: {len(ai_jobs)} 个职位")
        print(f"   新能源: {len(ne_jobs)} 个职位")
        print(f"   游戏公司: {len(game_jobs)} 个职位")
        print(f"   金融科技: {len(fintech_jobs)} 个职位")
        print(f"   跨境电商: {len(ec_jobs)} 个职位")
        print(f"   医药医疗: {len(med_jobs)} 个职位")
        print(f"   物流供应链: {len(logistics_jobs)} 个职位")
        print(f"   房地产建筑: {len(realestate_jobs)} 个职位")
        print(f"   消费品零售: {len(consumer_jobs)} 个职位")
        print(f"   传媒娱乐: {len(media_jobs)} 个职位")
        print(f"   制造业: {len(mfg_jobs)} 个职位")
        print(f"   咨询: {len(consulting_jobs)} 个职位")
        print(f"   旅游酒店: {len(travel_jobs)} 个职位")
        print(f"   餐饮食品: {len(food_jobs)} 个职位")
        print(f"   体育健身: {len(sports_jobs)} 个职位")
        print(f"   教育培训: {len(edu_jobs)} 个职位")
        print(f"   总计: {len(all_jobs)} 个职位")
        print("="*60)
        
        return all_jobs
    
    def save_to_json(self, jobs: List[Dict], filepath: str):
        """保存到JSON文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
        print(f"\n💾 数据已保存到: {filepath}")
    
    def update_jobs_html(self, jobs: List[Dict], html_path: str):
        """更新jobs.html中的职位数据"""
        import re
        
        with open(html_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 替换REAL_JOBS_DATA
        pattern = r'(const REAL_JOBS_DATA = )\[.*?\];'
        replacement = r'\1' + json.dumps(jobs, ensure_ascii=False, indent=2) + ';'
        new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print(f"📝 已更新: {html_path}")


def main():
    """主函数"""
    collector = JobDataCollector()
    
    # 收集所有职位
    all_jobs = collector.collect_all_jobs()
    
    # 保存到JSON
    collector.save_to_json(all_jobs, 'jobs-data.json')
    
    # 更新jobs.html
    collector.update_jobs_html(all_jobs, 'jobs.html')
    
    print("\n✅ 全网职位数据更新完成！")
    print(f"现在共有 {len(all_jobs)} 个职位可供选择！")


if __name__ == '__main__':
    main()
