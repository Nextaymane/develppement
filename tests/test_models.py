import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Session
from datetime import datetime, timedelta
from jose import jwt

# Configuration de la base de données pour les tests
DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Configuration des clés JWT pour les tests
SECRET_KEY = "testsecret"
ALGORITHM = "HS256"

@pytest.fixture(scope="module")
def db():
    # Crée la base de données et les tables
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_create_user(db):
    # Test de la création d'un utilisateur
    new_user = User(email="test@example.com", hashed_password="hashedpassword")
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    assert new_user.id is not None
    assert new_user.email == "test@example.com"

def test_create_session(db):
    # Test de la création d'une session utilisateur
    user = User(email="sessionuser@example.com", hashed_password="hashedpassword")
    db.add(user)
    db.commit()
    db.refresh(user)
    
    new_session = Session(user_id=user.id, token="sometoken", expires_at=datetime.utcnow() + timedelta(days=1))
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    
    assert new_session.id is not None
    assert new_session.user_id == user.id

def test_jwt_token_generation():
    # Test de la génération d'un token JWT
    data = {"sub": "testuser"}
    token = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)
    
    decoded_data = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert decoded_data["sub"] == "testuser"

def test_jwt_token_expiry():
    # Test de l'expiration d'un token JWT
    data = {"sub": "testuser", "exp": datetime.utcnow() + timedelta(seconds=1)}
    token = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)
    
    with pytest.raises(jwt.ExpiredSignatureError):
        # Attendre que le token expire
        import time
        time.sleep(2)
        jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

def test_multiple_sessions_limit(db):
    # Test de la limite de sessions multiples
    user = User(email="multisession@example.com", hashed_password="hashedpassword")
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Créer 5 sessions
    for i in range(5):
        session = Session(user_id=user.id, token=f"token{i}", expires_at=datetime.utcnow() + timedelta(days=1))
        db.add(session)
    db.commit()
    
    # Tenter de créer une 6ème session
    sixth_session = Session(user_id=user.id, token="token5", expires_at=datetime.utcnow() + timedelta(days=1))
    db.add(sixth_session)
    
    with pytest.raises(Exception):
        db.commit()  # Devrait échouer en raison de la limite de sessions

# Assurez-vous que les modèles User et Session sont correctement définis dans le fichier models.py