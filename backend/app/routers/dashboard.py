from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from datetime import date, datetime, timedelta
from typing import List, Optional
from decimal import Decimal
from app.core.database import get_db
from app.models.models import Customer, Pet, Boarding, TrainingOrder, TrainingSession, Product, SaleOrder, HealthRecord, Staff
from app.schemas.schemas import (
    DashboardOut, DashboardStats, RevenueStatsOut, RevenueSummary,
    RevenueTrendItem, TrainerStatsOut, TrainerStatsItem
)
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=DashboardOut)
def dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    today = date.today()
    total_customers = db.query(Customer).count()
    total_pets = db.query(Pet).count()
    boarding_today = db.query(Boarding).filter(Boarding.status == 'checked_in').count()
    active_trainings = db.query(TrainingOrder).filter(TrainingOrder.status == 'active').count()
    pending_reminders = db.query(HealthRecord).filter(HealthRecord.next_date <= today).count()
    today_revenue = db.query(func.coalesce(func.sum(SaleOrder.total_amount), 0)).filter(func.date(SaleOrder.created_at) == today).scalar() or 0
    stats = DashboardStats(
        total_customers=total_customers,
        total_pets=total_pets,
        boarding_today=boarding_today,
        active_trainings=active_trainings,
        pending_reminders=pending_reminders,
        today_revenue=today_revenue,
    )
    recent_boardings = db.query(Boarding).order_by(Boarding.check_in.desc()).limit(5).all()
    upcoming_sessions = db.query(TrainingSession).filter(TrainingSession.session_date >= today).order_by(TrainingSession.session_date.asc()).limit(5).all()
    low_stock_products = db.query(Product).filter(Product.stock <= 5).order_by(Product.stock.asc()).limit(5).all()
    return {
        "stats": stats,
        "recent_boardings": recent_boardings,
        "upcoming_sessions": upcoming_sessions,
        "low_stock_products": low_stock_products,
    }

@router.get("/revenue-stats", response_model=RevenueStatsOut)
def revenue_stats(
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    today = date.today()
    if not start_date:
        start_date = (today - timedelta(days=30)).isoformat()
    if not end_date:
        end_date = today.isoformat()

    start_dt = datetime.strptime(start_date, "%Y-%m-%d").date()
    end_dt = datetime.strptime(end_date, "%Y-%m-%d").date()

    def round2(d):
        return Decimal(d).quantize(Decimal('0.00'))

    sale_stats = db.query(
        func.date(SaleOrder.created_at).label('date'),
        func.sum(case(
            (SaleOrder.status == 'paid', SaleOrder.total_amount),
            else_=SaleOrder.paid_amount
        )).label('paid'),
        func.sum(case(
            (SaleOrder.status == 'paid', 0),
            else_=SaleOrder.total_amount - SaleOrder.paid_amount
        )).label('unpaid')
    ).filter(
        func.date(SaleOrder.created_at) >= start_dt,
        func.date(SaleOrder.created_at) <= end_dt
    ).group_by(func.date(SaleOrder.created_at)).all()

    boarding_paid_stats = db.query(
        func.date(Boarding.paid_at).label('date'),
        func.sum(Boarding.paid_amount).label('paid')
    ).filter(
        Boarding.payment_status == 'paid',
        Boarding.paid_amount > 0,
        func.date(Boarding.paid_at) >= start_dt,
        func.date(Boarding.paid_at) <= end_dt
    ).group_by(func.date(Boarding.paid_at)).all()

    boarding_paid_by_checkout = db.query(
        func.date(Boarding.check_out).label('date'),
        func.sum(Boarding.total_fee - Boarding.paid_amount).label('paid')
    ).filter(
        Boarding.payment_status != 'paid',
        Boarding.status == 'checked_out',
        Boarding.total_fee > 0,
        Boarding.paid_amount > 0,
        func.date(Boarding.check_out) >= start_dt,
        func.date(Boarding.check_out) <= end_dt
    ).group_by(func.date(Boarding.check_out)).all()

    boarding_unpaid_checked_out = db.query(
        func.date(Boarding.check_out).label('date'),
        func.sum(Boarding.total_fee - Boarding.paid_amount).label('unpaid')
    ).filter(
        Boarding.payment_status != 'paid',
        Boarding.status == 'checked_out',
        Boarding.total_fee > 0,
        func.date(Boarding.check_out) >= start_dt,
        func.date(Boarding.check_out) <= end_dt
    ).group_by(func.date(Boarding.check_out)).all()

    boarding_unpaid_checked_in = db.query(
        func.date(end_dt).label('date'),
        func.sum(
            case(
                (Boarding.total_fee > Boarding.paid_amount, Boarding.total_fee - Boarding.paid_amount),
                (Boarding.total_fee == 0, Boarding.daily_fee * (func.datediff(func.date(end_dt), func.date(Boarding.check_in)) + 1) - Boarding.paid_amount),
                else_=0
            )
        ).label('unpaid')
    ).filter(
        Boarding.status == 'checked_in',
        func.date(Boarding.check_in) <= end_dt
    ).group_by(func.date(end_dt)).all()

    training_sessions = db.query(
        func.date(TrainingSession.session_date).label('date'),
        TrainingOrder.payment_status.label('payment_status'),
        TrainingOrder.paid_amount.label('paid_amount'),
        TrainingOrder.amount.label('total_amount'),
        TrainingOrder.total_sessions.label('total_sessions'),
        func.count(TrainingSession.id).label('session_count')
    ).join(
        TrainingOrder, TrainingSession.order_id == TrainingOrder.id
    ).filter(
        TrainingSession.status == 'completed',
        func.date(TrainingSession.session_date) >= start_dt,
        func.date(TrainingSession.session_date) <= end_dt
    ).group_by(
        func.date(TrainingSession.session_date),
        TrainingOrder.payment_status,
        TrainingOrder.paid_amount,
        TrainingOrder.amount,
        TrainingOrder.total_sessions
    ).all()

    sale_dict = {str(s.date): (round2(s.paid or 0), round2(s.unpaid or 0)) for s in sale_stats}

    boarding_paid_dict = {}
    for b in boarding_paid_stats:
        date_str = str(b.date)
        boarding_paid_dict[date_str] = boarding_paid_dict.get(date_str, Decimal('0')) + round2(b.paid or 0)
    for b in boarding_paid_by_checkout:
        date_str = str(b.date)
        boarding_paid_dict[date_str] = boarding_paid_dict.get(date_str, Decimal('0')) + round2(b.paid or 0)

    boarding_unpaid_dict = {}
    for b in boarding_unpaid_checked_out:
        date_str = str(b.date)
        boarding_unpaid_dict[date_str] = boarding_unpaid_dict.get(date_str, Decimal('0')) + round2(b.unpaid or 0)
    for b in boarding_unpaid_checked_in:
        date_str = str(b.date)
        boarding_unpaid_dict[date_str] = boarding_unpaid_dict.get(date_str, Decimal('0')) + round2(b.unpaid or 0)

    training_paid_dict = {}
    training_unpaid_dict = {}
    for t in training_sessions:
        date_str = str(t.date)
        total_amount = Decimal(str(t.total_amount or 0))
        paid_amount = Decimal(str(t.paid_amount or 0))
        total_sessions = t.total_sessions or 1
        per_session = total_amount / total_sessions
        sessions_in_day = t.session_count or 1
        amount_for_day = per_session * sessions_in_day

        if t.payment_status == 'paid':
            training_paid_dict[date_str] = training_paid_dict.get(date_str, Decimal('0')) + round2(amount_for_day)
        else:
            unpaid_total = total_amount - paid_amount
            if unpaid_total > 0:
                unpaid_per_session = unpaid_total / total_sessions
                unpaid_for_day = unpaid_per_session * sessions_in_day
                training_unpaid_dict[date_str] = training_unpaid_dict.get(date_str, Decimal('0')) + round2(unpaid_for_day)
            if paid_amount > 0:
                paid_per_session = paid_amount / total_sessions
                paid_for_day = paid_per_session * sessions_in_day
                training_paid_dict[date_str] = training_paid_dict.get(date_str, Decimal('0')) + round2(paid_for_day)

    trend = []
    total_sale_paid = total_sale_unpaid = Decimal('0')
    total_boarding_paid = total_boarding_unpaid = Decimal('0')
    total_training_paid = total_training_unpaid = Decimal('0')

    current = start_dt
    while current <= end_dt:
        date_str = current.isoformat()
        s_paid, s_unpaid = sale_dict.get(date_str, (Decimal('0'), Decimal('0')))
        b_paid = round2(boarding_paid_dict.get(date_str, Decimal('0')))
        b_unpaid = round2(boarding_unpaid_dict.get(date_str, Decimal('0')))
        t_paid = round2(training_paid_dict.get(date_str, Decimal('0')))
        t_unpaid = round2(training_unpaid_dict.get(date_str, Decimal('0')))

        s_paid = round2(s_paid)
        s_unpaid = round2(s_unpaid)

        total_sale_paid += s_paid
        total_sale_unpaid += s_unpaid
        total_boarding_paid += b_paid
        total_boarding_unpaid += b_unpaid
        total_training_paid += t_paid
        total_training_unpaid += t_unpaid

        trend.append(RevenueTrendItem(
            date=date_str,
            sale_paid=s_paid,
            sale_unpaid=s_unpaid,
            boarding_paid=b_paid,
            boarding_unpaid=b_unpaid,
            training_paid=t_paid,
            training_unpaid=t_unpaid
        ))
        current += timedelta(days=1)

    total_paid = round2(total_sale_paid + total_boarding_paid + total_training_paid)
    total_unpaid = round2(total_sale_unpaid + total_boarding_unpaid + total_training_unpaid)

    return RevenueStatsOut(
        start_date=start_date,
        end_date=end_date,
        summary=RevenueSummary(
            sale_paid=round2(total_sale_paid),
            sale_unpaid=round2(total_sale_unpaid),
            boarding_paid=round2(total_boarding_paid),
            boarding_unpaid=round2(total_boarding_unpaid),
            training_paid=round2(total_training_paid),
            training_unpaid=round2(total_training_unpaid),
            total_paid=total_paid,
            total_unpaid=total_unpaid,
            grand_total=round2(total_paid + total_unpaid)
        ),
        trend=trend
    )

@router.get("/trainer-stats", response_model=TrainerStatsOut)
def trainer_stats(
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    today = date.today()
    if not start_date:
        start_date = (today - timedelta(days=30)).isoformat()
    if not end_date:
        end_date = today.isoformat()

    start_dt = datetime.strptime(start_date, "%Y-%m-%d").date()
    end_dt = datetime.strptime(end_date, "%Y-%m-%d").date()

    def round2(d):
        return Decimal(d).quantize(Decimal('0.00'))

    sessions = db.query(
        TrainingSession.trainer_id,
        Staff.name,
        TrainingSession.id.label('session_id'),
        TrainingSession.duration_minutes,
        TrainingOrder.payment_status.label('payment_status'),
        TrainingOrder.paid_amount.label('paid_amount'),
        TrainingOrder.amount.label('total_amount'),
        TrainingOrder.total_sessions.label('total_sessions')
    ).join(
        Staff, TrainingSession.trainer_id == Staff.id
    ).join(
        TrainingOrder, TrainingSession.order_id == TrainingOrder.id
    ).filter(
        func.date(TrainingSession.session_date) >= start_dt,
        func.date(TrainingSession.session_date) <= end_dt,
        TrainingSession.status == 'completed'
    ).all()

    trainer_agg = {}
    for s in sessions:
        key = (s.trainer_id, s.name)
        if key not in trainer_agg:
            trainer_agg[key] = {
                'session_count': 0,
                'total_duration': 0,
                'paid_amount': Decimal('0'),
                'unpaid_amount': Decimal('0')
            }
        agg = trainer_agg[key]
        agg['session_count'] += 1
        agg['total_duration'] += (s.duration_minutes or 0)

        total_amount = Decimal(str(s.total_amount or 0))
        paid_amount = Decimal(str(s.paid_amount or 0))
        total_sessions = s.total_sessions or 1
        per_session = total_amount / total_sessions

        if s.payment_status == 'paid':
            agg['paid_amount'] += round2(per_session)
        else:
            unpaid_total = total_amount - paid_amount
            if unpaid_total > 0:
                unpaid_per_session = unpaid_total / total_sessions
                agg['unpaid_amount'] += round2(unpaid_per_session)
            if paid_amount > 0:
                paid_per_session = paid_amount / total_sessions
                agg['paid_amount'] += round2(paid_per_session)

    trainers = []
    for (trainer_id, trainer_name), agg in trainer_agg.items():
        paid = round2(agg['paid_amount'])
        unpaid = round2(agg['unpaid_amount'])
        trainers.append(TrainerStatsItem(
            trainer_id=trainer_id,
            trainer_name=trainer_name,
            total_sessions=agg['session_count'],
            total_duration_minutes=agg['total_duration'],
            total_amount=round2(paid + unpaid),
            paid_amount=paid,
            unpaid_amount=unpaid
        ))

    return TrainerStatsOut(
        start_date=start_date,
        end_date=end_date,
        trainers=trainers
    )
