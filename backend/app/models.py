from sqlalchemy import Column, DateTime, Integer, Numeric, String, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class SalesTransaction(Base):
    __tablename__ = "sales_transactions"

    id = Column(Integer, primary_key=True)
    order_id = Column(Text, nullable=False)
    order_datetime = Column(DateTime, nullable=False)
    item_name = Column(Text, nullable=False)
    category = Column(Text, nullable=True)
    quantity = Column(Numeric, nullable=False)
    item_price = Column(Numeric, nullable=False)
    total_line_amount = Column(Numeric, nullable=False)
    payment_type = Column(Text, nullable=True)
    discount_amount = Column(Numeric, nullable=True)
    tax_amount = Column(Numeric, nullable=True)


class IngestionLog(Base):
    __tablename__ = "ingestion_logs"

    id = Column(Integer, primary_key=True)
    ingestion_time = Column(DateTime, nullable=False)
    filename = Column(Text, nullable=False)
    row_count = Column(Integer, nullable=False)
    table_name = Column(Text, nullable=False)
