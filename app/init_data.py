from datetime import datetime, timedelta
from app import db
from app.models import Task, Category, Tag

def init_mock_data():
    if Task.query.first() is not None:
        return
    
    categories = [
        Category(name='工作', name_en='Work', color='#3B82F6'),
        Category(name='学习', name_en='Study', color='#10B981'),
        Category(name='生活', name_en='Life', color='#F59E0B'),
        Category(name='健康', name_en='Health', color='#EF4444'),
    ]
    db.session.add_all(categories)
    
    tags = [
        Tag(name='重要', name_en='Important', color='#EF4444'),
        Tag(name='紧急', name_en='Urgent', color='#F59E0B'),
        Tag(name='日常', name_en='Daily', color='#10B981'),
        Tag(name='项目', name_en='Project', color='#8B5CF6'),
        Tag(name='会议', name_en='Meeting', color='#EC4899'),
    ]
    db.session.add_all(tags)
    db.session.commit()
    
    now = datetime.now()
    tasks = [
        Task(
            title='完成项目报告', 
            description='完成Q4季度项目总结报告',
            start_time=now.replace(hour=9, minute=0),
            end_time=now.replace(hour=11, minute=0),
            priority='high',
            status='pending',
            category_id=1
        ),
        Task(
            title='团队周会',
            description='每周团队进度同步会议',
            start_time=now.replace(hour=14, minute=0),
            end_time=now.replace(hour=15, minute=0),
            priority='medium',
            status='pending',
            category_id=1
        ),
        Task(
            title='学习Python Flask',
            description='完成Flask Web开发教程第5章',
            start_time=now + timedelta(days=1, hours=9),
            end_time=now + timedelta(days=1, hours=11),
            priority='medium',
            status='pending',
            category_id=2
        ),
        Task(
            title='健身锻炼',
            description='有氧运动30分钟+力量训练',
            start_time=now + timedelta(days=1, hours=18),
            end_time=now + timedelta(days=1, hours=19, minutes=30),
            priority='low',
            status='pending',
            category_id=4
        ),
        Task(
            title='购买生活用品',
            description='超市购物清单：牛奶、面包、水果',
            start_time=now + timedelta(days=2, hours=10),
            end_time=now + timedelta(days=2, hours=11),
            priority='low',
            status='pending',
            category_id=3
        ),
        Task(
            title='项目代码审查',
            description='审查新功能模块的代码提交',
            start_time=now + timedelta(days=2, hours=14),
            end_time=now + timedelta(days=2, hours=16),
            priority='high',
            status='completed',
            category_id=1
        ),
        Task(
            title='阅读技术文档',
            description='阅读Docker容器化部署文档',
            start_time=now + timedelta(days=3, hours=9),
            end_time=now + timedelta(days=3, hours=10),
            priority='medium',
            status='pending',
            category_id=2
        ),
        Task(
            title='客户需求讨论',
            description='与客户讨论新功能需求',
            start_time=now + timedelta(days=3, hours=15),
            end_time=now + timedelta(days=3, hours=16, minutes=30),
            priority='high',
            status='pending',
            category_id=1
        ),
        Task(
            title='整理工作笔记',
            description='整理本周学习笔记和工作心得',
            start_time=now + timedelta(days=4, hours=10),
            end_time=now + timedelta(days=4, hours=11),
            priority='low',
            status='completed',
            category_id=2
        ),
        Task(
            title='体检预约',
            description='预约年度健康体检',
            start_time=now + timedelta(days=5, hours=8),
            end_time=now + timedelta(days=5, hours=10),
            priority='medium',
            status='pending',
            category_id=4
        ),
    ]
    
    for task in tasks:
        if task.category_id == 1:
            task.tags = [tags[0], tags[3]]
        elif task.category_id == 2:
            task.tags = [tags[2]]
        elif task.category_id == 3:
            task.tags = [tags[2]]
        elif task.category_id == 4:
            task.tags = [tags[0]]
    
    db.session.add_all(tasks)
    db.session.commit()
