from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    DateTime,
    JSON,
    func,
)

from backend.database import Base


class Document(Base):

    __tablename__ = "documents"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    filename = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False)
    confidence = Column(Float, nullable=False)
    extracted_text = Column(Text, nullable=False)
    word_count = Column(Integer, nullable=False)
    model = Column(String(100), nullable=False)
    probabilities = Column(JSON, nullable=False)

    processing_time_seconds = Column(
        Float,
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
