#!/usr/bin/env python3
"""
求职招聘数据聚合服务
用于获取各大招聘平台的真实数据
"""

import http.server
import socketserver
import json
import urllib.request
import urllib.error
import ssl
import sqlite3
import hashlib
import secrets
import os
from datetime import datetime, timedelta
import threading
import time
import re

PORT = 8888
DB_PATH = 'jobs_users.db'

# 禁用SSL验证（用于某些证书问题的网站）
ssl._create_default_https_context = ssl._create_unverified_context

# ==================== 数据库模块 ====================

def init_database():
    """初始化数据库，创建所需的表"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 创建用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建收藏表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            job_id TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, job_id),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # 创建投递记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            job_id TEXT NOT NULL,
            company TEXT NOT NULL,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT '待投递',
            apply_date TEXT,
            notes TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # 创建用户token表（简单token方式）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL,
            expires_at TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    conn.close()
    print("[Database] 数据库初始化完成")


def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    """使用SHA256哈希密码（简单实现，生产环境建议使用bcrypt）"""
    salt = secrets.token_hex(16)
    pwdhash = hashlib.sha256((password + salt).encode()).hexdigest()
    return f"{salt}${pwdhash}"


def verify_password(password: str, hashed: str) -> bool:
    """验证密码"""
    try:
        salt, stored_hash = hashed.split('$')
        pwdhash = hashlib.sha256((password + salt).encode()).hexdigest()
        return pwdhash == stored_hash
    except:
        return False


def generate_token() -> str:
    """生成随机token"""
    return secrets.token_urlsafe(32)


# ==================== 认证中间件 ====================

class AuthManager:
    """用户认证管理器"""
    
    TOKEN_EXPIRY_DAYS = 7  # token有效期7天
    
    @staticmethod
    def get_user_from_token(token: str):
        """从token获取用户信息"""
        if not token:
            return None
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT u.id, u.username, u.email, u.created_at 
            FROM users u
            JOIN user_tokens t ON u.id = t.user_id
            WHERE t.token = ? AND t.expires_at > datetime('now')
        ''', (token,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row['id'],
                'username': row['username'],
                'email': row['email'],
                'created_at': row['created_at']
            }
        return None
    
    @staticmethod
    def create_token(user_id: int) -> str:
        """创建新的token"""
        token = generate_token()
        expires_at = (datetime.now() + timedelta(days=AuthManager.TOKEN_EXPIRY_DAYS)).isoformat()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO user_tokens (user_id, token, expires_at)
            VALUES (?, ?, ?)
        ''', (user_id, token, expires_at))
        
        conn.commit()
        conn.close()
        
        return token
    
    @staticmethod
    def invalidate_token(token: str) -> bool:
        """使token失效"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM user_tokens WHERE token = ?', (token,))
        
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        
        return affected > 0
    
    @staticmethod
    def clean_expired_tokens():
        """清理过期的token"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM user_tokens WHERE expires_at <= datetime("now")')
        
        conn.commit()
        conn.close()


def extract_token_from_request(handler) -> str:
    """从请求头中提取token"""
    auth_header = handler.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        return auth_header[7:]
    return None


def require_auth(handler):
    """装饰器：需要登录才能访问"""
    token = extract_token_from_request(handler)
    user = AuthManager.get_user_from_token(token)
    
    if not user:
        handler.send_json_response({
            'success': False,
            'error': '未登录或token已过期'
        }, status=401)
        return None, None
    
    return user, token


# ==================== HTTP请求处理器 ====================

class JobAPIHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # 添加CORS头，允许前端访问
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        # 原有API
        if self.path == '/api/jobs':
            self.get_all_jobs()
        elif self.path == '/api/jobs/guoqi':
            self.get_guoqi_jobs()
        elif self.path == '/api/jobs/github':
            self.get_github_jobs()
        elif self.path == '/api/stats':
            self.get_stats()
        # 用户认证API
        elif self.path == '/api/auth/me':
            self.get_current_user()
        # 收藏API
        elif self.path == '/api/favorites':
            self.get_favorites()
        elif self.path.startswith('/api/favorites/check/'):
            self.check_favorite()
        # 投递记录API
        elif self.path == '/api/applications':
            self.get_applications()
        else:
            super().do_GET()

    def do_POST(self):
        # 原有API
        if self.path == '/api/jobs/search':
            self.search_jobs()
        # 用户认证API
        elif self.path == '/api/auth/register':
            self.register_user()
        elif self.path == '/api/auth/login':
            self.login_user()
        elif self.path == '/api/auth/logout':
            self.logout_user()
        # 收藏API
        elif self.path == '/api/favorites':
            self.add_favorite()
        # 投递记录API
        elif self.path == '/api/applications':
            self.add_application()
        else:
            self.send_response(404)
            self.end_headers()

    def do_PUT(self):
        # 投递记录API
        if self.path.startswith('/api/applications/'):
            self.update_application()
        else:
            self.send_response(404)
            self.end_headers()

    def do_DELETE(self):
        # 收藏API
        if self.path.startswith('/api/favorites/'):
            self.delete_favorite()
        # 投递记录API
        elif self.path.startswith('/api/applications/'):
            self.delete_application()
        else:
            self.send_response(404)
            self.end_headers()

    # ==================== 原有API方法 ====================

    def get_all_jobs(self):
        """获取所有聚合的职位数据"""
        all_jobs = []
        
        # 获取国企央企数据
        guoqi_jobs = self.fetch_guoqi_jobs()
        all_jobs.extend(guoqi_jobs)
        
        # 这里可以添加更多数据源
        
        self.send_json_response(all_jobs)

    def get_guoqi_jobs(self):
        """获取国企央企招聘数据"""
        jobs = self.fetch_guoqi_jobs()
        self.send_json_response(jobs)

    def fetch_guoqi_jobs(self, keyword='', page_size=50):
        """从国资央企招聘平台获取数据"""
        try:
            url = "https://gp-api.iguopin.com/api/jobs/v1/list"
            data = {
                "page": 1,
                "page_size": page_size,
                "keyword": keyword,
                "nature": ["115xW5oQ"]  # 校招类型
            }
            
            headers = {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'Device': 'pc',
                'Subsite': 'cujiuye',
                'Version': '5.0.0',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.0'
            }
            
            req = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers=headers,
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode('utf-8'))
                
                if result.get('code') == 200 and result.get('data'):
                    jobs = []
                    for item in result['data'].get('list', []):
                        job = {
                            'id': f"guoqi_{item.get('job_id', '')}",
                            'type': 'company',
                            'title': item.get('job_name', ''),
                            'company': item.get('company_name', ''),
                            'location': item.get('district_list', [{}])[0].get('area_cn', '未知') if item.get('district_list') else '未知',
                            'salary': f"{item.get('min_wage', '')}-{item.get('max_wage', '')}k" if item.get('min_wage') and item.get('max_wage') else '面议',
                            'deadline': item.get('end_time', '').split(' ')[0] if item.get('end_time') else (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
                            'education': item.get('education_cn', '本科及以上'),
                            'description': self.clean_html(item.get('contents', '暂无描述'))[:200] + '...',
                            'tags': [item.get('nature_cn', '国企'), '校招'],
                            'link': f"https://www.iguopin.com/job/detail?id={item.get('job_id', '')}",
                            'source': 'guoqi',
                            'publish_time': item.get('start_time', '')
                        }
                        jobs.append(job)
                    return jobs
                    
        except Exception as e:
            print(f"获取国企数据失败: {e}")
            return []
        
        return []

    def get_github_jobs(self):
        """获取GitHub Jobs数据（示例）"""
        # GitHub Jobs API 已停止服务，这里返回示例数据
        # 可以替换为其他可用的API
        sample_jobs = [
            {
                'id': 'github_1',
                'type': 'company',
                'title': 'Software Engineer',
                'company': 'Tech Corp',
                'location': 'Remote',
                'salary': 'Competitive',
                'deadline': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
                'education': '本科及以上',
                'description': 'Looking for talented software engineers...',
                'tags': ['Remote', 'Full-time'],
                'link': '#',
                'source': 'github'
            }
        ]
        self.send_json_response(sample_jobs)

    def search_jobs(self):
        """根据关键词搜索职位"""
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            params = json.loads(post_data.decode('utf-8'))
            keyword = params.get('keyword', '')
            
            # 从国企平台搜索
            jobs = self.fetch_guoqi_jobs(keyword=keyword, page_size=100)
            
            self.send_json_response({
                'success': True,
                'count': len(jobs),
                'data': jobs
            })
        except Exception as e:
            self.send_json_response({
                'success': False,
                'error': str(e)
            }, status=500)

    def get_stats(self):
        """获取统计数据"""
        stats = {
            'total_sources': 1,
            'sources': ['国资央企招聘平台'],
            'last_update': datetime.now().isoformat(),
            'status': 'running'
        }
        self.send_json_response(stats)

    # ==================== 用户认证API ====================

    def register_user(self):
        """用户注册"""
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            params = json.loads(post_data.decode('utf-8'))
            username = params.get('username', '').strip()
            email = params.get('email', '').strip()
            password = params.get('password', '')
            
            # 验证输入
            if not username or not email or not password:
                self.send_json_response({
                    'success': False,
                    'error': '用户名、邮箱和密码不能为空'
                }, status=400)
                return
            
            # 验证邮箱格式
            if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
                self.send_json_response({
                    'success': False,
                    'error': '邮箱格式不正确'
                }, status=400)
                return
            
            # 验证密码长度
            if len(password) < 6:
                self.send_json_response({
                    'success': False,
                    'error': '密码长度至少6位'
                }, status=400)
                return
            
            # 验证用户名格式（字母数字下划线，3-20位）
            if not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):
                self.send_json_response({
                    'success': False,
                    'error': '用户名只能包含字母、数字和下划线，长度3-20位'
                }, status=400)
                return
            
            # 检查用户名或邮箱是否已存在
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
            if cursor.fetchone():
                conn.close()
                self.send_json_response({
                    'success': False,
                    'error': '用户名或邮箱已被注册'
                }, status=409)
                return
            
            # 创建用户
            password_hash = hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            self.send_json_response({
                'success': True,
                'message': '注册成功',
                'data': {
                    'id': user_id,
                    'username': username,
                    'email': email
                }
            }, status=201)
            
        except json.JSONDecodeError:
            self.send_json_response({
                'success': False,
                'error': '请求格式错误'
            }, status=400)
        except Exception as e:
            print(f"注册失败: {e}")
            self.send_json_response({
                'success': False,
                'error': '服务器内部错误'
            }, status=500)

    def login_user(self):
        """用户登录"""
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            params = json.loads(post_data.decode('utf-8'))
            username = params.get('username', '').strip()
            password = params.get('password', '')
            
            if not username or not password:
                self.send_json_response({
                    'success': False,
                    'error': '用户名和密码不能为空'
                }, status=400)
                return
            
            # 查询用户
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, email, password_hash, created_at
                FROM users
                WHERE username = ? OR email = ?
            ''', (username, username))
            
            row = cursor.fetchone()
            conn.close()
            
            if not row or not verify_password(password, row['password_hash']):
                self.send_json_response({
                    'success': False,
                    'error': '用户名或密码错误'
                }, status=401)
                return
            
            # 创建token
            token = AuthManager.create_token(row['id'])
            
            self.send_json_response({
                'success': True,
                'message': '登录成功',
                'data': {
                    'token': token,
                    'user': {
                        'id': row['id'],
                        'username': row['username'],
                        'email': row['email'],
                        'created_at': row['created_at']
                    }
                }
            })
            
        except json.JSONDecodeError:
            self.send_json_response({
                'success': False,
                'error': '请求格式错误'
            }, status=400)
        except Exception as e:
            print(f"登录失败: {e}")
            self.send_json_response({
                'success': False,
                'error': '服务器内部错误'
            }, status=500)

    def logout_user(self):
        """用户登出"""
        token = extract_token_from_request(self)
        
        if token and AuthManager.invalidate_token(token):
            self.send_json_response({
                'success': True,
                'message': '登出成功'
            })
        else:
            self.send_json_response({
                'success': True,
                'message': '已登出'
            })

    def get_current_user(self):
        """获取当前登录用户信息"""
        user, _ = require_auth(self)
        if user:
            self.send_json_response({
                'success': True,
                'data': user
            })

    # ==================== 收藏功能API ====================

    def get_favorites(self):
        """获取用户的收藏列表"""
        user, _ = require_auth(self)
        if not user:
            return
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, job_id, created_at
                FROM favorites
                WHERE user_id = ?
                ORDER BY created_at DESC
            ''', (user['id'],))
            
            rows = cursor.fetchall()
            conn.close()
            
            favorites = []
            for row in rows:
                favorites.append({
                    'id': row['id'],
                    'job_id': row['job_id'],
                    'created_at': row['created_at']
                })
            
            self.send_json_response({
                'success': True,
                'data': favorites
            })
            
        except Exception as e:
            print(f"获取收藏失败: {e}")
            self.send_json_response({
                'success': False,
                'error': '服务器内部错误'
            }, status=500)

    def add_favorite(self):
        """添加收藏"""
        user, _ = require_auth(self)
        if not user:
            return
        
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            params = json.loads(post_data.decode('utf-8'))
            job_id = params.get('job_id', '')
            
            if not job_id:
                self.send_json_response({
                    'success': False,
                    'error': 'job_id不能为空'
                }, status=400)
                return
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO favorites (user_id, job_id)
                VALUES (?, ?)
            ''', (user['id'], job_id))
            
            conn.commit()
            favorite_id = cursor.lastrowid
            conn.close()
            
            self.send_json_response({
                'success': True,
                'message': '收藏成功',
                'data': {
                    'id': favorite_id,
                    'job_id': job_id
                }
            }, status=201)
            
        except sqlite3.IntegrityError:
            self.send_json_response({
                'success': False,
                'error': '该职位已在收藏列表中'
            }, status=409)
        except Exception as e:
            print(f"添加收藏失败: {e}")
            self.send_json_response({
                'success': False,
                'error': '服务器内部错误'
            }, status=500)

    def delete_favorite(self):
        """取消收藏"""
        user, _ = require_auth(self)
        if not user:
            return
        
        # 解析路径中的job_id
        match = re.match(r'/api/favorites/(.+)$', self.path)
        if not match:
            self.send_json_response({
                'success': False,
                'error': '无效的请求路径'
            }, status=400)
            return
        
        job_id = match.group(1)
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM favorites
                WHERE user_id = ? AND job_id = ?
            ''', (user['id'], job_id))
            
            conn.commit()
            affected = cursor.rowcount
            conn.close()
            
            if affected > 0:
                self.send_json_response({
                    'success': True,
                    'message': '取消收藏成功'
                })
            else:
                self.send_json_response({
                    'success': False,
                    'error': '收藏记录不存在'
                }, status=404)
                
        except Exception as e:
            print(f"取消收藏失败: {e}")
            self.send_json_response({
                'success': False,
                'error': '服务器内部错误'
            }, status=500)

    def check_favorite(self):
        """检查是否已收藏某个职位"""
        user, _ = require_auth(self)
        if not user:
            return
        
        # 解析路径中的job_id
        match = re.match(r'/api/favorites/check/(.+)$', self.path)
        if not match:
            self.send_json_response({
                'success': False,
                'error': '无效的请求路径'
            }, status=400)
            return
        
        job_id = match.group(1)
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id FROM favorites
                WHERE user_id = ? AND job_id = ?
            ''', (user['id'], job_id))
            
            row = cursor.fetchone()
            conn.close()
            
            self.send_json_response({
                'success': True,
                'data': {
                    'is_favorite': row is not None
                }
            })
            
        except Exception as e:
            print(f"检查收藏状态失败: {e}")
            self.send_json_response({
                'success': False,
                'error': '服务器内部错误'
            }, status=500)

    # ==================== 投递记录API ====================

    def get_applications(self):
        """获取用户的投递记录列表"""
        user, _ = require_auth(self)
        if not user:
            return
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, job_id, company, title, status, apply_date, notes, created_at, updated_at
                FROM applications
                WHERE user_id = ?
                ORDER BY created_at DESC
            ''', (user['id'],))
            
            rows = cursor.fetchall()
            conn.close()
            
            applications = []
            for row in rows:
                applications.append({
                    'id': row['id'],
                    'job_id': row['job_id'],
                    'company': row['company'],
                    'title': row['title'],
                    'status': row['status'],
                    'apply_date': row['apply_date'],
                    'notes': row['notes'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                })
            
            self.send_json_response({
                'success': True,
                'data': applications
            })
            
        except Exception as e:
            print(f"获取投递记录失败: {e}")
            self.send_json_response({
                'success': False,
                'error': '服务器内部错误'
            }, status=500)

    def add_application(self):
        """添加投递记录"""
        user, _ = require_auth(self)
        if not user:
            return
        
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            params = json.loads(post_data.decode('utf-8'))
            job_id = params.get('job_id', '')
            company = params.get('company', '').strip()
            title = params.get('title', '').strip()
            status = params.get('status', '待投递')
            apply_date = params.get('apply_date')
            notes = params.get('notes', '')
            
            # 验证必填字段
            if not job_id or not company or not title:
                self.send_json_response({
                    'success': False,
                    'error': 'job_id、company和title不能为空'
                }, status=400)
                return
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO applications (user_id, job_id, company, title, status, apply_date, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user['id'], job_id, company, title, status, apply_date, notes))
            
            conn.commit()
            application_id = cursor.lastrowid
            
            # 获取新创建的记录
            cursor.execute('''
                SELECT * FROM applications WHERE id = ?
            ''', (application_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            self.send_json_response({
                'success': True,
                'message': '投递记录添加成功',
                'data': {
                    'id': row['id'],
                    'job_id': row['job_id'],
                    'company': row['company'],
                    'title': row['title'],
                    'status': row['status'],
                    'apply_date': row['apply_date'],
                    'notes': row['notes'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                }
            }, status=201)
            
        except json.JSONDecodeError:
            self.send_json_response({
                'success': False,
                'error': '请求格式错误'
            }, status=400)
        except Exception as e:
            print(f"添加投递记录失败: {e}")
            self.send_json_response({
                'success': False,
                'error': '服务器内部错误'
            }, status=500)

    def update_application(self):
        """更新投递记录"""
        user, _ = require_auth(self)
        if not user:
            return
        
        # 解析路径中的id
        match = re.match(r'/api/applications/(\d+)$', self.path)
        if not match:
            self.send_json_response({
                'success': False,
                'error': '无效的请求路径'
            }, status=400)
            return
        
        application_id = int(match.group(1))
        
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            params = json.loads(post_data.decode('utf-8'))
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # 检查记录是否存在且属于当前用户
            cursor.execute('''
                SELECT id FROM applications WHERE id = ? AND user_id = ?
            ''', (application_id, user['id']))
            
            if not cursor.fetchone():
                conn.close()
                self.send_json_response({
                    'success': False,
                    'error': '投递记录不存在'
                }, status=404)
                return
            
            # 构建更新字段
            update_fields = []
            values = []
            
            if 'company' in params:
                update_fields.append('company = ?')
                values.append(params['company'])
            if 'title' in params:
                update_fields.append('title = ?')
                values.append(params['title'])
            if 'status' in params:
                update_fields.append('status = ?')
                values.append(params['status'])
            if 'apply_date' in params:
                update_fields.append('apply_date = ?')
                values.append(params['apply_date'])
            if 'notes' in params:
                update_fields.append('notes = ?')
                values.append(params['notes'])
            
            if not update_fields:
                self.send_json_response({
                    'success': False,
                    'error': '没有要更新的字段'
                }, status=400)
                conn.close()
                return
            
            update_fields.append('updated_at = CURRENT_TIMESTAMP')
            values.append(application_id)
            
            query = f"UPDATE applications SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, values)
            
            conn.commit()
            
            # 获取更新后的记录
            cursor.execute('''
                SELECT * FROM applications WHERE id = ?
            ''', (application_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            self.send_json_response({
                'success': True,
                'message': '投递记录更新成功',
                'data': {
                    'id': row['id'],
                    'job_id': row['job_id'],
                    'company': row['company'],
                    'title': row['title'],
                    'status': row['status'],
                    'apply_date': row['apply_date'],
                    'notes': row['notes'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                }
            })
            
        except json.JSONDecodeError:
            self.send_json_response({
                'success': False,
                'error': '请求格式错误'
            }, status=400)
        except Exception as e:
            print(f"更新投递记录失败: {e}")
            self.send_json_response({
                'success': False,
                'error': '服务器内部错误'
            }, status=500)

    def delete_application(self):
        """删除投递记录"""
        user, _ = require_auth(self)
        if not user:
            return
        
        # 解析路径中的id
        match = re.match(r'/api/applications/(\d+)$', self.path)
        if not match:
            self.send_json_response({
                'success': False,
                'error': '无效的请求路径'
            }, status=400)
            return
        
        application_id = int(match.group(1))
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM applications
                WHERE id = ? AND user_id = ?
            ''', (application_id, user['id']))
            
            conn.commit()
            affected = cursor.rowcount
            conn.close()
            
            if affected > 0:
                self.send_json_response({
                    'success': True,
                    'message': '投递记录删除成功'
                })
            else:
                self.send_json_response({
                    'success': False,
                    'error': '投递记录不存在'
                }, status=404)
                
        except Exception as e:
            print(f"删除投递记录失败: {e}")
            self.send_json_response({
                'success': False,
                'error': '服务器内部错误'
            }, status=500)

    # ==================== 工具方法 ====================

    def send_json_response(self, data, status=200):
        """发送JSON响应"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8'))

    @staticmethod
    def clean_html(html):
        """清除HTML标签"""
        if not html:
            return ''
        import re
        clean = re.sub(r'<[^>]+>', '', html)
        clean = re.sub(r'\s+', ' ', clean)
        return clean.strip()

    def log_message(self, format, *args):
        """自定义日志输出"""
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {args[0]}")


# ==================== 定时任务 ====================

class JobDataUpdater:
    """定时更新职位数据的任务"""
    
    def __init__(self):
        self.jobs_cache = []
        self.last_update = None
        
    def start(self):
        """启动定时更新任务"""
        def update_loop():
            while True:
                print("[Updater] 正在更新职位数据...")
                # 这里可以实现数据缓存和更新逻辑
                self.last_update = datetime.now()
                print(f"[Updater] 数据更新完成: {self.last_update}")
                # 每30分钟更新一次
                time.sleep(1800)
        
        thread = threading.Thread(target=update_loop, daemon=True)
        thread.start()


class TokenCleaner:
    """定时清理过期token的任务"""
    
    @staticmethod
    def start():
        """启动定时清理任务"""
        def clean_loop():
            while True:
                try:
                    AuthManager.clean_expired_tokens()
                    print("[TokenCleaner] 过期token清理完成")
                except Exception as e:
                    print(f"[TokenCleaner] 清理失败: {e}")
                # 每天清理一次
                time.sleep(86400)
        
        thread = threading.Thread(target=clean_loop, daemon=True)
        thread.start()


# ==================== 主函数 ====================

def main():
    """主函数"""
    import os
    
    # 切换工作目录到脚本所在目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # 初始化数据库
    init_database()
    
    # 启动数据更新任务
    updater = JobDataUpdater()
    updater.start()
    
    # 启动token清理任务
    TokenCleaner.start()
    
    # 启动HTTP服务器
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), JobAPIHandler) as httpd:
        print(f"""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║           🎯 求职招聘数据服务已启动！                    ║
║                                                          ║
║   📡 API地址: http://localhost:{PORT}/api/jobs             ║
║   📊 统计信息: http://localhost:{PORT}/api/stats           ║
║   🏛️  国企数据: http://localhost:{PORT}/api/jobs/guoqi     ║
║                                                          ║
║   🔐 认证API:                                              ║
║      POST   /api/auth/register   - 用户注册              ║
║      POST   /api/auth/login      - 用户登录              ║
║      POST   /api/auth/logout     - 用户登出              ║
║      GET    /api/auth/me         - 获取当前用户信息      ║
║                                                          ║
║   ⭐ 收藏API:                                              ║
║      GET    /api/favorites           - 获取收藏列表      ║
║      POST   /api/favorites           - 添加收藏          ║
║      DELETE /api/favorites/:job_id   - 取消收藏          ║
║      GET    /api/favorites/check/:job_id - 检查收藏状态  ║
║                                                          ║
║   📝 投递记录API:                                          ║
║      GET    /api/applications       - 获取投递记录       ║
║      POST   /api/applications       - 添加投递记录       ║
║      PUT    /api/applications/:id   - 更新投递记录       ║
║      DELETE /api/applications/:id   - 删除投递记录       ║
║                                                          ║
║   按 Ctrl+C 停止服务                                     ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
        """)
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n✅ 服务已停止")


if __name__ == '__main__':
    main()
