from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.billing.models import Expense
from .models import Item


class InventoryExpenseReportTests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user('boss', password='x-Long-pass-91', role=User.Role.MANAGER)
        self.client.force_login(self.manager)
        self.item = Item.objects.create(name='Shampoo', unit='litres', reorder_level=2)

    def move(self, action, amount):
        return self.client.post(reverse('inventory:stock'), {
            'move_stock': '', 'stock-item': self.item.pk, 'stock-action': action, 'stock-amount': amount})

    def test_stock_never_goes_negative(self):
        self.move('in', '5')
        self.move('out', '2')
        self.assertContains(self.move('out', '10'), 'Only 3')
        self.move('in', '-4')
        self.item.refresh_from_db()
        self.assertEqual((self.item.quantity, self.item.movements.count()), (3, 2))

    def test_expense_and_report(self):
        self.client.post(reverse('billing:expenses'), {
            'date': '2026-01-05', 'category': 'supplies', 'description': 'Soap', 'amount': '500'})
        self.assertEqual(Expense.objects.get().recorded_by, self.manager)
        response = self.client.get(reverse('billing:reports'), {'from': '2026-01-01', 'to': '2026-01-31'})
        self.assertContains(response, 'Cleaning supplies: KSh 500')
        self.assertEqual(self.client.get(reverse('billing:reports'), {'from': '2026-02-30'}).status_code, 200)

    def test_managers_only(self):
        self.client.force_login(User.objects.create_user('amina', password='x-Long-pass-91'))
        for name in ('inventory:stock', 'billing:expenses', 'billing:reports'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 403)
