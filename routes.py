from flask import Blueprint, render_template, request, redirect, flash
from flask_login import login_required, current_user
from models import db, Registration, Requirement, User
import os
from werkzeug.utils import secure_filename
from flask import send_file
from pdf_utils import generate_exam_docket

routes = Blueprint('routes', __name__)

# -----------------------
# STUDENT REGISTRATION
# -----------------------
@routes.route('/student/register', methods=['GET', 'POST'])
@login_required
def student_register():
    # You can make intake dynamic if needed
    intake = "2025 Jan Intake"
    # Get active requirements for this intake
    requirements = Requirement.query.filter_by(intake=intake, active=True).all()

    if request.method == 'POST':
        amount = float(request.form['amount'])
        proof = request.files['proof']

        filename = secure_filename(proof.filename)
        proof.save(os.path.join('uploads', filename))

        # Get list of requirement IDs selected by student
        selected_requirements = request.form.getlist('requirements')
        # Check if student selected all required items
        requirements_met = len(selected_requirements) == len(requirements)

        # Save registration
        reg = Registration(
            student_id=current_user.id,
            amount_paid=amount,
            payment_proof=filename,
            requirements_met=requirements_met
        )
        db.session.add(reg)
        db.session.commit()
        flash("Registration submitted successfully!", "success")
        return redirect('/dashboard')

    return render_template('student_register.html', requirements=requirements)

# -----------------------
# CLINICAL APPROVAL
# -----------------------
@routes.route('/clinical/approve', methods=['GET', 'POST'])
@login_required
def clinical_approve():
    if request.method == 'POST':
        reg = Registration.query.get(request.form['reg_id'])
        reg.approved_by_clinical = True
        db.session.commit()

    regs = Registration.query.all()
    return render_template('approval.html', registrations=regs)

# -----------------------
# EXAM DOCKET
# -----------------------
@routes.route('/student/exam_docket')
@login_required
def exam_docket():
    reg = Registration.query.filter_by(student_id=current_user.id).first()
    
    if not reg:
        return "You have not registered for the semester."
    
    if reg.fee_percentage() < 100:
        return "Exam docket locked: Full payment required."
    
    if not reg.requirements_met:
        return "Exam docket locked: Requirements not complete."
    
    if not (reg.approved_by_clinical and reg.approved_by_accounts and reg.approved_by_principal):
        return "Exam docket locked: Awaiting approvals."
    
    file_path = generate_exam_docket(current_user, reg)
    return send_file(file_path, as_attachment=True)

# -----------------------
# CLINICAL REQUIREMENTS CRUD
# -----------------------
@routes.route('/clinical/requirements', methods=['GET', 'POST'])
@login_required
def clinical_requirements():
    if current_user.role != 'clinical':
        return "Access Denied"
    
    if request.method == 'POST':
        name = request.form['req_name']
        intake = request.form['intake']
        req = Requirement(name=name, intake=intake)
        db.session.add(req)
        db.session.commit()
        flash("Requirement added!", "success")
        return redirect('/clinical/requirements')
    
    requirements = Requirement.query.all()
    return render_template('clinical_requirements.html', requirements=requirements)

@routes.route('/clinical/requirements/toggle/<int:req_id>')
@login_required
def toggle_requirement(req_id):
    req = Requirement.query.get(req_id)
    if req:
        req.active = not req.active
        db.session.commit()
    return redirect('/clinical/requirements')

@routes.route('/clinical/requirements/delete/<int:req_id>')
@login_required
def delete_requirement(req_id):
    req = Requirement.query.get(req_id)
    if req:
        db.session.delete(req)
        db.session.commit()
    return redirect('/clinical/requirements')

# -----------------------
# STUDENT DASHBOARD REQUIREMENT CHECK COLORS
# -----------------------
@routes.route('/student/dashboard')
@login_required
def student_dashboard():
    intake = "2025 Jan Intake"
    requirements = Requirement.query.filter_by(intake=intake, active=True).all()
    reg = Registration.query.filter_by(student_id=current_user.id).first()
    completed_requirements = []

    if reg:
        completed_requirements = request.args.getlist('requirements')  # IDs of requirements checked by student

    return render_template(
        'student_dashboard.html',
        requirements=requirements,
        reg=reg,
        completed_requirements=completed_requirements
    )
# -----------------------
# ACCOUNTS DASHBOARD
# -----------------------
@routes.route('/accounts/verify', methods=['GET', 'POST'])
@login_required
def accounts_verify():
    if current_user.role != 'accounts':
        return "Access Denied"

    if request.method == 'POST':
        reg = Registration.query.get(request.form['reg_id'])
        # Simple verification: mark approved by accounts
        reg.approved_by_accounts = True
        db.session.commit()
        flash(f"Student {reg.student_id} payment verified!", "success")
        return redirect('/accounts/verify')

    # Show students who have completed clinical approval
    regs = Registration.query.filter_by(approved_by_clinical=True).all()
    return render_template('accounts_verify.html', registrations=regs)
# -----------------------
# PRINCIPAL DASHBOARD - FINAL APPROVAL
# -----------------------
@routes.route('/principal/approve', methods=['GET', 'POST'])
@login_required
def principal_approve():
    if current_user.role != 'principal':
        return "Access Denied"

    if request.method == 'POST':
        reg = Registration.query.get(request.form['reg_id'])
        reg.approved_by_principal = True
        db.session.commit()
        flash(f"Student {reg.student_id} fully approved!", "success")
        return redirect('/principal/approve')

    # Show students who have been approved by Clinical & Accounts but not yet by Principal
    regs = Registration.query.filter(
        Registration.approved_by_clinical == True,
        Registration.approved_by_accounts == True,
        Registration.approved_by_principal == False
    ).all()
    return render_template('principal_approve.html', registrations=regs)

# -----------------------
# POST ASSIGNMENT
# -----------------------
@routes.route('/tutor/assignments', methods=['GET', 'POST'])
@login_required
def tutor_assignments():
    if current_user.role != 'tutor':
        return "Access Denied"

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        due_date = request.form['due_date']

        assignment = Assignment(
            title=title,
            description=description,
            due_date=datetime.strptime(due_date, '%Y-%m-%d'),
            posted_by=current_user.id
        )
        db.session.add(assignment)
        db.session.commit()
        flash("Assignment posted!", "success")
        return redirect('/tutor/assignments')

    assignments = Assignment.query.order_by(Assignment.due_date).all()
    return render_template('tutor_assignments.html', assignments=assignments)

# -----------------------
# POST CA
# -----------------------
@routes.route('/tutor/ca', methods=['GET', 'POST'])
@login_required
def tutor_ca():
    if current_user.role != 'tutor':
        return "Access Denied"

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']

        ca = CA(
            title=title,
            description=description,
            posted_by=current_user.id
        )
        db.session.add(ca)
        db.session.commit()
        flash("CA posted!", "success")
        return redirect('/tutor/ca')

    cas = CA.query.order_by(CA.created_at.desc()).all()
    return render_template('tutor_ca.html', cas=cas)

@routes.route('/student/academics')
@login_required
def student_academics():
    if current_user.role != 'student':
        return "Access Denied"

    assignments = Assignment.query.order_by(Assignment.due_date).all()
    cas = CA.query.order_by(CA.created_at.desc()).all()
    return render_template('student_academics.html', assignments=assignments, cas=cas)
