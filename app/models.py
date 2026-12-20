
from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    category_id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    expenses: Mapped[list["Expense"]] = relationship(
        back_populates="category"
    )


class Expense(Base):
    __tablename__ = "expenses"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="ck_expense_amount_positive"
        ),
        UniqueConstraint(
            "source_record_key",
            name="uq_expenses_source_record_key"
        ),
        UniqueConstraint(
            "export_id",
            name="uq_expenses_export_id"
        ),
    )

    expense_id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    source_record_key: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    export_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        default=uuid4,
        nullable=False
    )

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.category_id"),
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    expense_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    category: Mapped["Category"] = relationship(
        back_populates="expenses"
    )
