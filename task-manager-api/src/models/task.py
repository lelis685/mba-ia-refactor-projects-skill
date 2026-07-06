from database import db
from datetime import datetime
import json

class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default='pending')
    priority = db.Column(db.Integer, default=3)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    def to_dict(self):
        data = {}
        data['id'] = self.id
        data['title'] = self.title
        data['description'] = self.description
        data['status'] = self.status
        data['priority'] = self.priority
        data['user_id'] = self.user_id
        data['category_id'] = self.category_id
        data['created_at'] = str(self.created_at)
        data['updated_at'] = str(self.updated_at)
        data['due_date'] = str(self.due_date) if self.due_date else None
        data['tags'] = self.tags.split(',') if self.tags else []
        data['overdue'] = self.is_overdue()
        return data

    def validate_status(self, new_status):
        valid = ['pending', 'in_progress', 'done', 'cancelled']
        return new_status in valid

    def validate_priority(self, p):
        return 1 <= p <= 5

    def is_overdue(self):
        if self.due_date:
            if self.due_date < datetime.utcnow():
                return self.status != 'done' and self.status != 'cancelled'
        return False

    def save(self):
        try:
            db.session.add(self)
            db.session.commit()
            return self
        except Exception as e:
            db.session.rollback()
            raise e

    def delete(self):
        try:
            db.session.delete(self)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            raise e

    @classmethod
    def get_all(cls):
        return cls.query.all()

    @classmethod
    def get_by_id(cls, id):
        return cls.query.get(id)

    @classmethod
    def filter_tasks(cls, query=None, status=None, priority=None, user_id=None):
        tasks = cls.query
        if query:
            tasks = tasks.filter(
                db.or_(
                    cls.title.like(f'%{query}%'),
                    cls.description.like(f'%{query}%')
                )
            )
        if status:
            tasks = tasks.filter(cls.status == status)
        if priority:
            tasks = tasks.filter(cls.priority == int(priority))
        if user_id:
            tasks = tasks.filter(cls.user_id == int(user_id))
        return tasks.all()
