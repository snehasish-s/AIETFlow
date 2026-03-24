from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app import db
from models import Hardware, BorrowRequest

student_bp = Blueprint('student', __name__)


def student_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'student':
            flash('Access denied. Students only.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated


@student_bp.route('/dashboard')
@login_required
@student_required
def dashboard():
    my_requests = BorrowRequest.query.filter_by(user_id=current_user.id)\
        .order_by(BorrowRequest.created_at.desc()).all()
    total = len(my_requests)
    pending = sum(1 for r in my_requests if r.status == 'pending')
    approved = sum(1 for r in my_requests if r.status == 'approved')
    rejected = sum(1 for r in my_requests if r.status == 'rejected')
    return render_template('student_dashboard.html',
                           requests=my_requests,
                           total=total,
                           pending=pending,
                           approved=approved,
                           rejected=rejected)


@student_bp.route('/hardware')
@login_required
@student_required
def hardware_list():
    category = request.args.get('category', '')
    college = request.args.get('college', '')
    search = request.args.get('search', '')

    query = Hardware.query

    if category:
        query = query.filter_by(category=category)
    if college:
        query = query.filter_by(college=college)
    if search:
        query = query.filter(Hardware.name.ilike(f'%{search}%'))

    hardware_items = query.order_by(Hardware.created_at.desc()).all()

    categories = db.session.query(Hardware.category).distinct().all()
    colleges = db.session.query(Hardware.college).distinct().all()

    return render_template('hardware_list.html',
                           hardware_items=hardware_items,
                           categories=[c[0] for c in categories],
                           colleges=[c[0] for c in colleges],
                           selected_category=category,
                           selected_college=college,
                           search=search)


@student_bp.route('/request/<int:hardware_id>', methods=['POST'])
@login_required
@student_required
def request_borrow(hardware_id):
    hw = Hardware.query.get_or_404(hardware_id)

    if hw.quantity < 1 or hw.status == 'Not Available':
        flash('Sorry, this hardware is currently not available.', 'warning')
        return redirect(url_for('student.hardware_list'))

    existing = BorrowRequest.query.filter_by(
        user_id=current_user.id,
        hardware_id=hardware_id,
        status='pending'
    ).first()
    if existing:
        flash('You already have a pending request for this hardware.', 'warning')
        return redirect(url_for('student.hardware_list'))

    duration = int(request.form.get('duration', 7))
    notes = request.form.get('notes', '')

    borrow_req = BorrowRequest(
        user_id=current_user.id,
        hardware_id=hardware_id,
        duration_days=duration,
        notes=notes
    )
    db.session.add(borrow_req)
    db.session.commit()

    flash(f'Borrow request for "{hw.name}" submitted successfully! Waiting for admin approval.', 'success')
    return redirect(url_for('student.dashboard'))


@student_bp.route('/cancel/<int:request_id>', methods=['POST'])
@login_required
@student_required
def cancel_request(request_id):
    req = BorrowRequest.query.get_or_404(request_id)
    if req.user_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('student.dashboard'))
    if req.status != 'pending':
        flash('Only pending requests can be cancelled.', 'warning')
        return redirect(url_for('student.dashboard'))
    db.session.delete(req)
    db.session.commit()
    flash('Request cancelled successfully.', 'info')
    return redirect(url_for('student.dashboard'))
