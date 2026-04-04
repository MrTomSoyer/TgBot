from sqlalchemy import Column, Integer, BigInteger, String, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

def create_tables(engine):
    #Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    telegram_id = Column(BigInteger, unique=True, nullable=False)
    username = Column(String(100), nullable=True)


class Words(Base):
    __tablename__ = "words"
    id = Column(Integer, primary_key=True)
    ru_word = Column(String(100), nullable=False)
    en_word = Column(String(100), nullable=False)


class UserWords(Base):
    __tablename__ = "user_words"
    telegram_id = Column(BigInteger, ForeignKey("users.telegram_id", ondelete="CASCADE"), primary_key=True)
    word_id = Column(Integer, ForeignKey("words.id", ondelete="CASCADE"), primary_key=True)

    telegram = relationship("Users", backref="user_words")
    word = relationship("Words", backref="user_words")