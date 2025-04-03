import datetime

from . import db

class coughDatabase(db.Model):
    __tablename__ = 'coughTable'

    request_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    lab_id = db.Column(db.String, nullable=False)
    limit = db.Column(db.Integer, nullable=True, default=100)
    offset = db.Column(db.Integer, nullable=True, default=0)
    start = db.Column(db.DateTime, nullable=True)
    end = db.Column(db.DateTime, nullable=True)
    patient_id = db.Column(db.String, nullable=True)
    status = db.Column(db.String, nullable=True)
    urgent = db.Column(db.Boolean, nullable=True)


    def to_dict(self):
        return {
            'request_id': self.request_id,
            'lab_id': self.lab_id,
            'limit': self.limit,
            'offset': self.offset,
            'start': self.start,
            'end':self.end,
            'patient_id': self.patient_id,
            'status': self.status,
            'urgent':self.urgent,
        }
    
    def __rep__(self):
        return f'<coughDatabase request_id={self.request_id}, lab_id={self.lab_id}, limit={self.limit}, offset={self.offset}, start={self.start}, end={self.end}, patient_id={self.patient_id}, status={self.status}, urgent={self.urgent}>'