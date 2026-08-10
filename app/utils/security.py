from argon2 import PasswordHasher

ph = PasswordHasher()

def hash_password(password_plaintext):
    return ph.hash(password_plaintext)