from flask import Flask, render_template, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import random
import json
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance', 'taskmanager.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here'

db = SQLAlchemy(app)

# 数据库模型
class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    name_en = db.Column(db.String(50), nullable=False)
    color = db.Column(db.String(20), default='#3B82F6')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Tag(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(30), nullable=False)
    name_en = db.Column(db.String(30), nullable=False)
    color = db.Column(db.String(20), default='#10B981')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# 任务-标签关联表
task_tags = db.Table('task_tags',
    db.Column('task_id', db.Integer, db.ForeignKey('task.id'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('tag.id'), primary_key=True)
)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    priority = db.Column(db.String(20), default='medium')  # low, medium, high
    status = db.Column(db.String(20), default='pending')  # pending, in_progress, completed
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    category = db.relationship('Category', backref='tasks')
    tags = db.relationship('Tag', secondary=task_tags, backref='tasks')

# 路由
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/tasks')
def tasks_page():
    return render_template('tasks.html')

@app.route('/calendar')
def calendar_page():
    return render_template('calendar.html')

@app.route('/categories')
def categories_page():
    return render_template('categories.html')

@app.route('/statistics')
def statistics_page():
    return render_template('statistics.html')

# API 路由
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    status = request.args.get('status')
    category_id = request.args.get('category_id')
    priority = request.args.get('priority')
    
    query = Task.query
    
    if status:
        query = query.filter_by(status=status)
    if category_id:
        query = query.filter_by(category_id=category_id)
    if priority:
        query = query.filter_by(priority=priority)
    
    tasks = query.order_by(Task.start_date.desc()).all()
    return jsonify([task_to_dict(task) for task in tasks])

@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    
    task = Task(
        title=data['title'],
        description=data.get('description', ''),
        start_date=datetime.fromisoformat(data['start_date']),
        end_date=datetime.fromisoformat(data['end_date']),
        priority=data.get('priority', 'medium'),
        status=data.get('status', 'pending'),
        category_id=data.get('category_id')
    )
    
    # 添加标签
    if 'tag_ids' in data:
        tags = Tag.query.filter(Tag.id.in_(data['tag_ids'])).all()
        task.tags = tags
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify(task_to_dict(task)), 201

@app.route('/api/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify(task_to_dict(task))

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()
    
    task.title = data.get('title', task.title)
    task.description = data.get('description', task.description)
    if 'start_date' in data:
        task.start_date = datetime.fromisoformat(data['start_date'])
    if 'end_date' in data:
        task.end_date = datetime.fromisoformat(data['end_date'])
    task.priority = data.get('priority', task.priority)
    task.status = data.get('status', task.status)
    task.category_id = data.get('category_id', task.category_id)
    
    # 更新标签
    if 'tag_ids' in data:
        tags = Tag.query.filter(Tag.id.in_(data['tag_ids'])).all()
        task.tags = tags
    
    db.session.commit()
    return jsonify(task_to_dict(task))

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'Task deleted successfully'})

@app.route('/api/tasks/<int:task_id>/status', methods=['PATCH'])
def update_task_status(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()
    task.status = data.get('status', task.status)
    db.session.commit()
    return jsonify(task_to_dict(task))

@app.route('/api/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify([category_to_dict(cat) for cat in categories])

@app.route('/api/categories', methods=['POST'])
def create_category():
    data = request.get_json()
    category = Category(
        name=data['name'],
        name_en=data.get('name_en', data['name']),
        color=data.get('color', '#3B82F6')
    )
    db.session.add(category)
    db.session.commit()
    return jsonify(category_to_dict(category)), 201

@app.route('/api/categories/<int:category_id>', methods=['PUT'])
def update_category(category_id):
    category = Category.query.get_or_404(category_id)
    data = request.get_json()
    category.name = data.get('name', category.name)
    category.name_en = data.get('name_en', category.name_en)
    category.color = data.get('color', category.color)
    db.session.commit()
    return jsonify(category_to_dict(category))

@app.route('/api/categories/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    db.session.delete(category)
    db.session.commit()
    return jsonify({'message': 'Category deleted successfully'})

@app.route('/api/tags', methods=['GET'])
def get_tags():
    tags = Tag.query.all()
    return jsonify([tag_to_dict(tag) for tag in tags])

@app.route('/api/tags', methods=['POST'])
def create_tag():
    data = request.get_json()
    tag = Tag(
        name=data['name'],
        name_en=data.get('name_en', data['name']),
        color=data.get('color', '#10B981')
    )
    db.session.add(tag)
    db.session.commit()
    return jsonify(tag_to_dict(tag)), 201

@app.route('/api/tags/<int:tag_id>', methods=['PUT'])
def update_tag(tag_id):
    tag = Tag.query.get_or_404(tag_id)
    data = request.get_json()
    tag.name = data.get('name', tag.name)
    tag.name_en = data.get('name_en', tag.name_en)
    tag.color = data.get('color', tag.color)
    db.session.commit()
    return jsonify(tag_to_dict(tag))

@app.route('/api/tags/<int:tag_id>', methods=['DELETE'])
def delete_tag(tag_id):
    tag = Tag.query.get_or_404(tag_id)
    db.session.delete(tag)
    db.session.commit()
    return jsonify({'message': 'Tag deleted successfully'})

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    # 总体统计
    total_tasks = Task.query.count()
    completed_tasks = Task.query.filter_by(status='completed').count()
    pending_tasks = Task.query.filter_by(status='pending').count()
    in_progress_tasks = Task.query.filter_by(status='in_progress').count()
    
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    # 按优先级统计
    priority_stats = {}
    for priority in ['low', 'medium', 'high']:
        count = Task.query.filter_by(priority=priority).count()
        completed = Task.query.filter_by(priority=priority, status='completed').count()
        priority_stats[priority] = {'total': count, 'completed': completed}
    
    # 按分类统计
    category_stats = []
    categories = Category.query.all()
    for cat in categories:
        count = Task.query.filter_by(category_id=cat.id).count()
        completed = Task.query.filter_by(category_id=cat.id, status='completed').count()
        category_stats.append({
            'id': cat.id,
            'name': cat.name,
            'name_en': cat.name_en,
            'total': count,
            'completed': completed,
            'color': cat.color
        })
    
    # 月度统计（最近6个月）
    monthly_stats = []
    today = datetime.now()
    for i in range(5, -1, -1):
        month_start = today.replace(day=1) - timedelta(days=i*30)
        month_end = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)
        
        month_tasks = Task.query.filter(
            Task.created_at >= month_start,
            Task.created_at < month_end
        ).count()
        
        month_completed = Task.query.filter(
            Task.status == 'completed',
            Task.updated_at >= month_start,
            Task.updated_at < month_end
        ).count()
        
        monthly_stats.append({
            'month': month_start.strftime('%Y-%m'),
            'total': month_tasks,
            'completed': month_completed
        })
    
    return jsonify({
        'overview': {
            'total': total_tasks,
            'completed': completed_tasks,
            'pending': pending_tasks,
            'in_progress': in_progress_tasks,
            'completion_rate': round(completion_rate, 1)
        },
        'by_priority': priority_stats,
        'by_category': category_stats,
        'monthly': monthly_stats
    })

# 辅助函数
def task_to_dict(task):
    return {
        'id': task.id,
        'title': task.title,
        'description': task.description,
        'start_date': task.start_date.isoformat(),
        'end_date': task.end_date.isoformat(),
        'priority': task.priority,
        'status': task.status,
        'category_id': task.category_id,
        'category': category_to_dict(task.category) if task.category else None,
        'tags': [tag_to_dict(tag) for tag in task.tags],
        'created_at': task.created_at.isoformat(),
        'updated_at': task.updated_at.isoformat()
    }

def category_to_dict(category):
    if not category:
        return None
    return {
        'id': category.id,
        'name': category.name,
        'name_en': category.name_en,
        'color': category.color
    }

def tag_to_dict(tag):
    if not tag:
        return None
    return {
        'id': tag.id,
        'name': tag.name,
        'name_en': tag.name_en,
        'color': tag.color
    }

def init_db():
    with app.app_context():
        db.create_all()
        
        # 检查是否已有数据
        if Category.query.first() is None:
            # 创建默认分类
            categories = [
                Category(name='工作', name_en='Work', color='#3B82F6'),
                Category(name='个人', name_en='Personal', color='#10B981'),
                Category(name='学习', name_en='Study', color='#F59E0B'),
                Category(name='健康', name_en='Health', color='#EF4444'),
                Category(name='其他', name_en='Other', color='#6B7280')
            ]
            db.session.add_all(categories)
            db.session.commit()
        
        if Tag.query.first() is None:
            # 创建默认标签
            tags = [
                Tag(name='紧急', name_en='Urgent', color='#EF4444'),
                Tag(name='重要', name_en='Important', color='#F59E0B'),
                Tag(name='日常', name_en='Daily', color='#3B82F6'),
                Tag(name='长期', name_en='Long-term', color='#8B5CF6'),
                Tag(name='会议', name_en='Meeting', color='#10B981')
            ]
            db.session.add_all(tags)
            db.session.commit()
        
        # 生成模拟任务数据
        if Task.query.first() is None:
            generate_mock_tasks()

def generate_mock_tasks():
    categories = Category.query.all()
    tags = Tag.query.all()
    
    priorities = ['low', 'medium', 'high']
    statuses = ['pending', 'in_progress', 'completed']
    
    # 任务标题模板
    task_templates = [
        ('完成项目报告', 'Complete project report'),
        ('团队会议', 'Team meeting'),
        ('代码审查', 'Code review'),
        ('客户沟通', 'Client communication'),
        ('学习新技术', 'Learn new technology'),
        ('健身锻炼', 'Workout exercise'),
        ('阅读书籍', 'Read books'),
        ('购物清单', 'Shopping list'),
        ('预约医生', 'Doctor appointment'),
        ('整理文件', 'Organize files'),
        ('编写文档', 'Write documentation'),
        ('修复Bug', 'Fix bugs'),
        ('设计评审', 'Design review'),
        ('产品规划', 'Product planning'),
        ('数据分析', 'Data analysis')
    ]
    
    # 生成30个模拟任务
    today = datetime.now()
    for i in range(30):
        template = random.choice(task_templates)
        start_date = today + timedelta(days=random.randint(-15, 15))
        end_date = start_date + timedelta(hours=random.randint(1, 8))
        
        task = Task(
            title=template[0],
            description=f'{template[1]} - {i+1}',
            start_date=start_date,
            end_date=end_date,
            priority=random.choice(priorities),
            status=random.choice(statuses),
            category_id=random.choice(categories).id if categories else None
        )
        
        # 随机添加标签
        if tags and random.random() > 0.3:
            num_tags = random.randint(1, min(3, len(tags)))
            task.tags = random.sample(tags, num_tags)
        
        db.session.add(task)
    
    db.session.commit()

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
