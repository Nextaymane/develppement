import jwt
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional
from fastapi import HTTPException, status
from passlib.context import CryptContext

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
JWT_SECRET_KEY = "your_jwt_secret_key"  # This should be stored securely
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES = 30

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_jwt_token(data: Dict[str, str]) -> str:
    """
    Create a JWT token with the given data payload.
    
    :param data: A dictionary containing user data to encode in the token.
    :return: A JWT token as a string.
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=JWT_EXPIRATION_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    logger.info("JWT token created successfully.")
    return encoded_jwt

def verify_jwt_token(token: str) -> Optional[Dict[str, str]]:
    """
    Verify a JWT token and return the decoded data if valid.
    
    :param token: The JWT token to verify.
    :return: The decoded data if the token is valid, otherwise None.
    :raises HTTPException: If the token is invalid or expired.
    """
    try:
        decoded_data = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        logger.info("JWT token verified successfully.")
        return decoded_data
    except jwt.ExpiredSignatureError:
        logger.error("JWT token has expired.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        logger.error("Invalid JWT token.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    :param password: The plain text password to hash.
    :return: The hashed password.
    """
    hashed_password = pwd_context.hash(password)
    logger.info("Password hashed successfully.")
    return hashed_password

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.
    
    :param plain_password: The plain text password to verify.
    :param hashed_password: The hashed password to compare against.
    :return: True if the password matches, False otherwise.
    """
    is_valid = pwd_context.verify(plain_password, hashed_password)
    if is_valid:
        logger.info("Password verification successful.")
    else:
        logger.warning("Password verification failed.")
    return is_valid