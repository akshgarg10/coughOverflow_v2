from flask import Flask
from flask_sqlalchemy import SQLAlchemy


def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///db.sqlite"

    from cough_overflow.models import db
    from cough_overflow.models.coughDb import coughDatabase
    db.init_app(app)

    with app.app_context():
        db.create_all()
        db.session.commit()


    from cough_overflow.views.routes import api
    app.register_blueprint(api)

    return app