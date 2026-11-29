from flask import Blueprint

disaster_bp = Blueprint("disaster",__name__)

from disaster import routes