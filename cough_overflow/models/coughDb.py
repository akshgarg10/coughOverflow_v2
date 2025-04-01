import datetime

from. import db

class coughDatabase(db.Model):
    __tablename__ = 'coughTable'

    lab_id = db.Column(db.String, primary_key=True)
    limit = db.Column(db.Integer, nullable=True, default=100)
    offset = db.Column(db.Integer, nullable=True, default=0)
    start = db.Column(db.DateTime, nullable=True)
    end = db.Column(db.DateTime, nullable=True)
    patient_id = db.Column(db.String, nullable=True)
    status = db.Column(db.String, nullable=True)
    urgent = db.Column(db.Boolean, nullable=True)


    def to_dict(self):
        return {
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
        return f'<coughDatabase lab_id={self.lab_id}, limit={self.limit}, offset={self.offset}, start={self.start}, end={self.end}, patient_id={self.patient_id}, status={self.status}, urgent={self.urgent}>'