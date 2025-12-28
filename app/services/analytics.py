from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session
from sqlalchemy import text


def get_avg_repair_time(db: Session) -> dict[str, Any]:
    row = db.execute(
        text(
            """
            SELECT
              AVG(EXTRACT(EPOCH FROM (closed_at - received_at)) / 3600.0) AS avg_hours,
              COUNT(*)::int AS repairs_closed
            FROM repair_orders
            WHERE closed_at IS NOT NULL
            """
        )
    ).mappings().one()

    avg_hours = row["avg_hours"]
    repairs_closed = row["repairs_closed"]

    explanation = (
        "Среднее время рассчитано по закрытым ремонтам (closed_at IS NOT NULL). "
        "Если значение отсутствует, значит в базе пока нет закрытых заказов."
    )

    return {"avg_hours": float(avg_hours) if avg_hours is not None else None, "repairs_closed": repairs_closed, "explanation": explanation}


def get_status_distribution(db: Session) -> dict[str, Any]:
    rows = db.execute(
        text(
            """
            SELECT status, COUNT(*)::int AS cnt
            FROM repair_orders
            GROUP BY status
            ORDER BY cnt DESC, status ASC
            """
        )
    ).mappings().all()

    total = sum(r["cnt"] for r in rows)
    items = [{"status": r["status"], "count": r["cnt"]} for r in rows]

    explanation = (
        "Распределение статусов позволяет увидеть текущую нагрузку и долю заказов "
        "на разных стадиях (NEW / IN_PROGRESS / WAITING_PART / DONE / CANCELLED)."
    )
    return {"total": total, "items": items, "explanation": explanation}


def get_top_parts(db: Session, limit: int = 10) -> dict[str, Any]:
    rows = db.execute(
        text(
            """
            SELECT
              p.part_id,
              p.sku,
              p.name,
              SUM(rp.qty)::int AS total_qty
            FROM repair_part rp
            JOIN parts p ON p.part_id = rp.part_id
            GROUP BY p.part_id, p.sku, p.name
            ORDER BY total_qty DESC, p.sku ASC
            LIMIT :limit
            """
        ),
        {"limit": limit},
    ).mappings().all()

    items = [dict(r) for r in rows]
    explanation = "Топ запчастей по расходу (сумма qty в repair_part). Используется для планирования закупок и минимальных остатков."
    return {"items": items, "explanation": explanation}


def get_waiting_part_share(db: Session) -> dict[str, Any]:
    row = db.execute(
        text(
            """
            SELECT
              SUM(CASE WHEN status = 'WAITING_PART' THEN 1 ELSE 0 END)::int AS waiting_part,
              COUNT(*)::int AS total
            FROM repair_orders
            """
        )
    ).mappings().one()

    waiting_part = row["waiting_part"]
    total = row["total"]
    share = (waiting_part / total) if total else None
    explanation = (
        "Доля WAITING_PART показывает, насколько сроки ремонта зависят от поставок и управления запасами. "
        "Высокое значение обычно означает необходимость улучшить складские остатки или работу с поставщиками."
    )
    return {"waiting_part": waiting_part, "total": total, "share": share, "explanation": explanation}


def get_bottlenecks_by_status(db: Session) -> dict[str, Any]:
    rows = db.execute(
        text(
            """
            SELECT
              status,
              AVG(EXTRACT(EPOCH FROM (closed_at - received_at)) / 3600.0) AS avg_hours,
              COUNT(*)::int AS repairs_closed
            FROM repair_orders
            WHERE closed_at IS NOT NULL
            GROUP BY status
            ORDER BY avg_hours DESC NULLS LAST
            """
        )
    ).mappings().all()

    items = [
        {
            "status": r["status"],
            "avg_hours": float(r["avg_hours"]) if r["avg_hours"] is not None else None,
            "repairs_closed": r["repairs_closed"],
        }
        for r in rows
    ]

    explanation = (
        "«Узкие места» представлены как средняя длительность ремонта (в часах) по статусам для закрытых заказов. "
        "Если какой-то статус имеет заметно большее среднее время, его стоит анализировать отдельно."
    )
    return {"items": items, "explanation": explanation}
