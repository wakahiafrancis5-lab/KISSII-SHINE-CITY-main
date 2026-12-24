from io import BytesIO
from xml.sax.saxutils import escape

from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def render(invoice, business, receipt=None):
    """PDF bytes for an invoice, or for the receipt of a successful payment."""
    styles = getSampleStyleSheet()
    booking = invoice.booking
    title = f'Receipt {receipt.receipt_number}' if receipt else f'Invoice {invoice.number}'

    def p(text, style='Normal'):
        return Paragraph(escape(str(text)), styles[style])

    story = [p(business.business_name, 'Title')]
    story += [p(line) for line in (business.address, business.phone, business.email) if line]
    story += [Spacer(1, 18), p(title, 'Heading2')]
    if receipt and receipt.method == 'mpesa_test':
        story.append(p('TEST PAYMENT: no money was moved.', 'Heading3'))

    payment = invoice.payment
    customer = booking.customer
    service = booking.service.name
    if booking.option_name:
        service += f': {booking.option_name} x {booking.quantity}'
    rows = [
        ('Customer', customer.get_full_name() or customer.username),
        ('Service', service),
        ('Visit', f'{booking.date:%d %b %Y}, {booking.get_slot_display().lower()}'),
        ('Address', booking.address),
        ('Invoice', f'{invoice.number}, {timezone.localtime(invoice.created):%d %b %Y}'),
    ]
    if receipt:
        rows += [('Paid by', receipt.get_method_display()),
                 ('Paid on', f'{timezone.localtime(receipt.paid_at):%d %b %Y %H:%M}')]
        rows.append(('Amount paid', f'KSh {receipt.amount:,.2f}'))
    else:
        status = 'Paid' if payment else ('Cancelled' if booking.status == 'cancelled' else 'Unpaid')
        if payment and payment.method == 'mpesa_test':
            status = 'Paid (test payment, no money moved)'
        rows += [('Status', status), ('Total', f'KSh {invoice.amount:,.2f}')]

    table = Table([[p(label), p(value)] for label, value in rows], colWidths=[110, 340])
    table.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, -1), .5, colors.lightgrey),
                               ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                               ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7)]))
    buffer = BytesIO()
    SimpleDocTemplate(buffer, pagesize=A4, title=title).build(story + [table])
    return buffer.getvalue()
