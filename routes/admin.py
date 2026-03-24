from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from datetime import datetime, timedelta
from app import db
from models import Hardware, BorrowRequest, User

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admins only.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated


# ── Dashboard ──────────────────────────────────────────────────────────────────

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_hw = Hardware.query.count()
    total_users = User.query.filter_by(role='student').count()
    pending_req = BorrowRequest.query.filter_by(status='pending').count()
    approved_req = BorrowRequest.query.filter_by(status='approved').count()
    recent_requests = BorrowRequest.query.order_by(BorrowRequest.created_at.desc()).limit(10).all()
    return render_template('admin_dashboard.html',
                           total_hw=total_hw,
                           total_users=total_users,
                           pending_req=pending_req,
                           approved_req=approved_req,
                           recent_requests=recent_requests)


# ── Hardware CRUD ──────────────────────────────────────────────────────────────

@admin_bp.route('/hardware')
@login_required
@admin_required
def hardware_list():
    items = Hardware.query.order_by(Hardware.created_at.desc()).all()
    return render_template('admin_hardware.html', items=items)


@admin_bp.route('/hardware/add', methods=['GET', 'POST'])
@login_required
@admin_required
def hardware_add():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        quantity = int(request.form.get('quantity', 1))
        college = request.form.get('college', '').strip()
        status = 'Available' if quantity > 0 else 'Not Available'

        if not all([name, category, college]):
            flash('Name, category, and college are required.', 'danger')
            return render_template('hardware_form.html', action='Add', item=None)

        hw = Hardware(name=name, category=category, description=description,
                      quantity=quantity, college=college, status=status)
        db.session.add(hw)
        db.session.commit()
        flash(f'Hardware "{name}" added successfully!', 'success')
        return redirect(url_for('admin.hardware_list'))

    return render_template('hardware_form.html', action='Add', item=None)


@admin_bp.route('/hardware/edit/<int:hw_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def hardware_edit(hw_id):
    hw = Hardware.query.get_or_404(hw_id)

    if request.method == 'POST':
        hw.name = request.form.get('name', hw.name).strip()
        hw.category = request.form.get('category', hw.category).strip()
        hw.description = request.form.get('description', hw.description).strip()
        hw.quantity = int(request.form.get('quantity', hw.quantity))
        hw.college = request.form.get('college', hw.college).strip()
        hw.status = 'Available' if hw.quantity > 0 else 'Not Available'

        db.session.commit()
        flash(f'Hardware "{hw.name}" updated successfully!', 'success')
        return redirect(url_for('admin.hardware_list'))

    return render_template('hardware_form.html', action='Edit', item=hw)


@admin_bp.route('/hardware/delete/<int:hw_id>', methods=['POST'])
@login_required
@admin_required
def hardware_delete(hw_id):
    hw = Hardware.query.get_or_404(hw_id)
    BorrowRequest.query.filter_by(hardware_id=hw_id).delete()
    db.session.delete(hw)
    db.session.commit()
    flash(f'Hardware "{hw.name}" deleted.', 'info')
    return redirect(url_for('admin.hardware_list'))


# ── Requests Management ────────────────────────────────────────────────────────

@admin_bp.route('/requests')
@login_required
@admin_required
def requests_list():
    status_filter = request.args.get('status', '')
    query = BorrowRequest.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    all_requests = query.order_by(BorrowRequest.created_at.desc()).all()
    return render_template('admin_requests.html', requests=all_requests,
                           status_filter=status_filter, now=datetime.utcnow())


@admin_bp.route('/requests/approve/<int:req_id>', methods=['POST'])
@login_required
@admin_required
def approve_request(req_id):
    req = BorrowRequest.query.get_or_404(req_id)
    req.status = 'approved'
    req.borrow_date = datetime.utcnow()
    req.return_date = datetime.utcnow() + timedelta(days=req.duration_days)

    # Reduce hardware quantity
    if req.hardware.quantity > 0:
        req.hardware.quantity -= 1
    if req.hardware.quantity == 0:
        req.hardware.status = 'Not Available'

    db.session.commit()
    flash(f'Request #{req_id} approved! Return due: {req.return_date.strftime("%d %b %Y")}', 'success')
    return redirect(url_for('admin.requests_list'))


@admin_bp.route('/requests/reject/<int:req_id>', methods=['POST'])
@login_required
@admin_required
def reject_request(req_id):
    req = BorrowRequest.query.get_or_404(req_id)
    req.status = 'rejected'
    db.session.commit()
    flash(f'Request #{req_id} rejected.', 'warning')
    return redirect(url_for('admin.requests_list'))


@admin_bp.route('/requests/return/<int:req_id>', methods=['POST'])
@login_required
@admin_required
def mark_returned(req_id):
    req = BorrowRequest.query.get_or_404(req_id)
    req.return_status = 'returned'
    req.hardware.quantity += 1
    req.hardware.status = 'Available'
    db.session.commit()
    flash(f'Hardware "{req.hardware.name}" marked as returned!', 'success')
    return redirect(url_for('admin.requests_list'))


# ── Users Management ───────────────────────────────────────────────────────────

@admin_bp.route('/users')
@login_required
@admin_required
def users_list():
    users = User.query.filter_by(role='student').order_by(User.created_at.desc()).all()
    return render_template('admin_users.html', users=users)
