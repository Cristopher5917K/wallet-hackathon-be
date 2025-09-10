# En el conjunto de datos que quiero separar ( en este caso este tipo de rutas ), importo...
from flask import Blueprint, request, jsonify # Blueprint para modularizar y relacionar con app
from flask_bcrypt import Bcrypt                                  # Bcrypt para encriptación
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity   # Jwt para tokens
from models import User                                          # importar tabla "User" de models
from database import db                                          # importa la db desde database.py
from datetime import timedelta                                   # importa tiempo especifico para rendimiento de token válido


admin_bp = Blueprint('admin', __name__)     # instanciar admin_bp desde clase Blueprint para crear las rutas.

bcrypt = Bcrypt()
jwt = JWTManager()

# RUTA TEST de http://127.0.0.1:5000/admin_bp que muestra "Hola mundo":
@admin_bp.route('/', methods=['GET'])
def show_hello_world():
     return "Hola mundo",200


@admin_bp.route('/register/main-user',methods=['POST'])
def add_main_user():
    try:
        body_from=request.json
        
        email=body_from.get('email')
        password=body_from.get('password')
        name=body_from.get('name')
        role=body_from.get('role','user')

        if not email or not password or not name:
            return jsonify({"Error":"Datos incompletos"}),400
        
        exist_user=User.query.filter_by(email=email).first()
        if exist_user:
            return jsonify({"Error":"El enail ya se encuentra en usi"}),409
        
        password_hash=bcrypt.generate_password_hash(password).decode('utf-8')
        new_user=User(email=email,password=password_hash,name=name,role=role)

        db.session.add(new_user)
        db.session.commit()

        token_admin = create_access_token(
    identity=str(new_user.id),
    additional_claims={
        "role": new_user.role
    },
    expires_delta=timedelta(hours=5))
        
        return jsonify({
            "msg": "Usuario admin creado con éxito",
            "token": token_admin,
            "user": {
                "id": new_user.id,
                "name": new_user.name,
                "email": new_user.email,
                "role": new_user.role
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'Error':str(e)}), 500


@admin_bp.route('/main-user', methods=['GET'])
def get_main_user():
    try:
        main_users = User.query.filter_by(role='admin').all()
        if not main_users:
            return jsonify({"Error": "No se encontraron usuarios"}), 404

        users_list = []
        for user in main_users:
            users_list.append({
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role
            })
        return jsonify(users_list), 200

    except Exception as e:
        return jsonify({'Error': str(e)}), 500


@admin_bp.route("/just-user", methods=["POST"])
def add_just_user():
    try:
        body_froms=request.json
        email=body_froms.get('email')
        password=body_froms.get('password')
        name=body_froms.get('name')
        role=body_froms.get('role','user')
        if not email or not password or not name:
            return jsonify ({"Error":"Campos incompletos"}),400
        
        exist_user=User.query.filter_by(email=email).first()
        if exist_user:
            return jsonify({"Error":"El correo ya se encuentra en uso"}),409
        
        password_hash=bcrypt.generate_password_hash(password).decode('utf-8')
        new_user=User(email=email,password=password_hash,name=name,role=role)

        db.session.add(new_user)
        db.session.commit()

        return jsonify({"msg":"Usuario creado con exito"}),201
    
    except Exception as error:
        return jsonify({"Error":str(error)}),500
    

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_all_users():
    try:
        current_user_id = get_jwt_identity()  # Esto es un string con el id
        current_user = User.query.get(int(current_user_id))  # Buscamos en la DB

        if not current_user or current_user.role != 'admin':
            return jsonify({"Error":"Acceso no autorizado"}),403
        
        users = User.query.all()
        users_list = []
        for user in users:
            users_list.append({
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role
            })
        
        return jsonify(users_list),200

    except Exception as e:
        return jsonify({'Error': str(e)}), 500
