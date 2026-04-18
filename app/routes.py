from datetime import datetime
from flask import render_template, request, jsonify
from app import db
from app.models import Task, Category, Tag

def register_routes(app):
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/calendar')
    def calendar_view():
        return render_template('calendar.html')

    @app.route('/categories')
    def categories_view():
        return render_template('categories.html')

    @app.route('/statistics')
    def statistics_view():
        return render_template('statistics.html')

    @app.route('/api/tasks', methods=['GET'])
    def get_tasks():
        tasks = Task.query.all()
        return jsonify([task.to_dict() for task in tasks])

    @app.route('/api/tasks', methods=['POST'])
    def create_task():
        data = request.get_json()
        task = Task(
            title=data.get('title'),
            description=data.get('description', ''),
            start_time=datetime.fromisoformat(data['start_time']) if data.get('start_time') else datetime.now(),
            end_time=datetime.fromisoformat(data['end_time']) if data.get('end_time') else None,
            priority=data.get('priority', 'medium'),
            status=data.get('status', 'pending'),
            category_id=data.get('category_id')
        )
        if data.get('tag_ids'):
            tags = Tag.query.filter(Tag.id.in_(data['tag_ids'])).all()
            task.tags = tags
        db.session.add(task)
        db.session.commit()
        return jsonify(task.to_dict()), 201

    @app.route('/api/tasks/<int:task_id>', methods=['PUT'])
    def update_task(task_id):
        task = Task.query.get_or_404(task_id)
        data = request.get_json()
        
        if 'title' in data:
            task.title = data['title']
        if 'description' in data:
            task.description = data['description']
        if 'start_time' in data:
            task.start_time = datetime.fromisoformat(data['start_time'])
        if 'end_time' in data:
            task.end_time = datetime.fromisoformat(data['end_time']) if data['end_time'] else None
        if 'priority' in data:
            task.priority = data['priority']
        if 'status' in data:
            task.status = data['status']
        if 'category_id' in data:
            task.category_id = data['category_id']
        if 'tag_ids' in data:
            tags = Tag.query.filter(Tag.id.in_(data['tag_ids'])).all()
            task.tags = tags
        
        db.session.commit()
        return jsonify(task.to_dict())

    @app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
    def delete_task(task_id):
        task = Task.query.get_or_404(task_id)
        db.session.delete(task)
        db.session.commit()
        return jsonify({'message': 'Task deleted successfully'})

    @app.route('/api/categories', methods=['GET'])
    def get_categories():
        categories = Category.query.all()
        return jsonify([cat.to_dict() for cat in categories])

    @app.route('/api/categories', methods=['POST'])
    def create_category():
        data = request.get_json()
        category = Category(
            name=data.get('name'),
            name_en=data.get('name_en'),
            color=data.get('color', '#3B82F6')
        )
        db.session.add(category)
        db.session.commit()
        return jsonify(category.to_dict()), 201

    @app.route('/api/categories/<int:category_id>', methods=['PUT'])
    def update_category(category_id):
        category = Category.query.get_or_404(category_id)
        data = request.get_json()
        
        if 'name' in data:
            category.name = data['name']
        if 'name_en' in data:
            category.name_en = data['name_en']
        if 'color' in data:
            category.color = data['color']
        
        db.session.commit()
        return jsonify(category.to_dict())

    @app.route('/api/categories/<int:category_id>', methods=['DELETE'])
    def delete_category(category_id):
        category = Category.query.get_or_404(category_id)
        db.session.delete(category)
        db.session.commit()
        return jsonify({'message': 'Category deleted successfully'})

    @app.route('/api/tags', methods=['GET'])
    def get_tags():
        tags = Tag.query.all()
        return jsonify([tag.to_dict() for tag in tags])

    @app.route('/api/tags', methods=['POST'])
    def create_tag():
        data = request.get_json()
        tag = Tag(
            name=data.get('name'),
            name_en=data.get('name_en'),
            color=data.get('color', '#10B981')
        )
        db.session.add(tag)
        db.session.commit()
        return jsonify(tag.to_dict()), 201

    @app.route('/api/tags/<int:tag_id>', methods=['PUT'])
    def update_tag(tag_id):
        tag = Tag.query.get_or_404(tag_id)
        data = request.get_json()
        
        if 'name' in data:
            tag.name = data['name']
        if 'name_en' in data:
            tag.name_en = data['name_en']
        if 'color' in data:
            tag.color = data['color']
        
        db.session.commit()
        return jsonify(tag.to_dict())

    @app.route('/api/tags/<int:tag_id>', methods=['DELETE'])
    def delete_tag(tag_id):
        tag = Tag.query.get_or_404(tag_id)
        db.session.delete(tag)
        db.session.commit()
        return jsonify({'message': 'Tag deleted successfully'})

    @app.route('/api/statistics', methods=['GET'])
    def get_statistics():
        total_tasks = Task.query.count()
        completed_tasks = Task.query.filter_by(status='completed').count()
        pending_tasks = Task.query.filter_by(status='pending').count()
        
        high_priority = Task.query.filter_by(priority='high').count()
        medium_priority = Task.query.filter_by(priority='medium').count()
        low_priority = Task.query.filter_by(priority='low').count()
        
        categories = Category.query.all()
        category_stats = []
        for cat in categories:
            category_stats.append({
                'name': cat.name,
                'name_en': cat.name_en,
                'count': cat.tasks.count(),
                'completed': cat.tasks.filter_by(status='completed').count()
            })
        
        return jsonify({
            'total': total_tasks,
            'completed': completed_tasks,
            'pending': pending_tasks,
            'completion_rate': round(completed_tasks / total_tasks * 100, 1) if total_tasks > 0 else 0,
            'priority': {
                'high': high_priority,
                'medium': medium_priority,
                'low': low_priority
            },
            'categories': category_stats
        })
