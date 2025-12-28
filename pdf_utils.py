from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def generate_slip(student, reg):
    file = f"uploads/slip_{student.id}.pdf"
    c = canvas.Canvas(file, pagesize=A4)
    c.drawString(100, 800, "OFFICIAL REGISTRATION SLIP")
    c.drawString(100, 770, f"Student: {student.fullname}")
    c.drawString(100, 740, f"Amount Paid: {reg.amount_paid}")
    c.drawString(100, 710, "Status: CLEARED FOR CLASSES")
    c.save()
    return file

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os

def generate_exam_docket(student, reg):
    file = f"uploads/exam_docket_{student.id}.pdf"
    c = canvas.Canvas(file, pagesize=A4)
    
    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(150, 800, "EXAM DOCKET")
    
    # Student Info
    c.setFont("Helvetica", 12)
    c.drawString(100, 760, f"Student Name: {student.fullname}")
    c.drawString(100, 740, f"Student ID: {student.id}")
    
    # Payment & requirements
    c.drawString(100, 720, f"Fees Paid: {reg.amount_paid}")
    c.drawString(100, 700, "Requirements: Completed ✅")
    c.drawString(100, 680, "Approvals: Clinical ✅ Accounts ✅ Principal ✅")
    
    # Footer
    c.drawString(100, 640, "Status: CLEARED FOR EXAMS")
    c.save()
    return file
