"""
core.management.commands.seed_data
-----------------------------------
Populates the database with realistic sample data so the system is fully
explorable immediately after installation: one Manager, two Employees,
suppliers, customers, products, import/export orders, payments, and a
couple of pending inventory approval requests.

Usage: python manage.py seed_data [--flush]
"""
import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from suppliers.models import Supplier
from customers.models import Customer
from inventory.models import Product
from imports.models import ImportOrder
from exports.models import ExportOrder
from payments.models import Payment
from employees.models import Employee
from approvals.models import InventoryRequest


class Command(BaseCommand):
    help = "Seed the database with sample IEMS data for demo/testing purposes."

    def add_arguments(self, parser):
        parser.add_argument('--flush', action='store_true', help='Delete existing seeded data before creating new records.')

    @transaction.atomic
    def handle(self, *args, **options):
        if options['flush']:
            self.stdout.write("Flushing existing sample data...")
            InventoryRequest.objects.all().delete()
            Payment.objects.all().delete()
            ExportOrder.objects.all().delete()
            ImportOrder.objects.all().delete()
            Product.objects.all().delete()
            Employee.objects.all().delete()
            Customer.objects.all().delete()
            Supplier.objects.all().delete()
            User.objects.exclude(username='owner@').delete()

        self.stdout.write("Creating Manager & Employee accounts...")
        manager, _ = User.objects.get_or_create(
            username='manager1', defaults=dict(
                first_name='Amelia', last_name='Cross', email='manager1@iems.local',
                role=User.MANAGER, phone='+1-202-555-0143'))
        manager.set_password('Manager@123')
        manager.save()

        emp_users_data = [
            ('employee1', 'Ravi', 'Shah', 'employee1@iems.local', '+91-98765-43210', 'IMPORTS'),
            ('employee2', 'Sara', 'Malik', 'employee2@iems.local', '+91-98765-11223', 'EXPORTS'),
        ]
        employees = []
        for username, first, last, email, phone, dept in emp_users_data:
            user, _ = User.objects.get_or_create(
                username=username, defaults=dict(
                    first_name=first, last_name=last, email=email, role=User.EMPLOYEE, phone=phone))
            user.set_password('Employee@123')
            user.save()
            employee, _ = Employee.objects.get_or_create(
                user=user, defaults=dict(
                    department=dept, gender='MALE' if first == 'Ravi' else 'FEMALE',
                    dob=date(1994, 5, 12), joining_date=date(2023, 1, 10), salary=45000,
                    address='221B Trade Street', emergency_contact_name='Family Contact',
                    emergency_contact_phone='+1-000-000-0000'))
            employees.append(user)

        self.stdout.write("Creating suppliers...")
        suppliers_data = [
            ('Shenzhen Electro Manufacturing Co.', 'Li Wei', 'China'),
            ('Global Textile Traders Ltd.', 'Amir Khan', 'Bangladesh'),
            ('Rhineland Machine Parts GmbH', 'Hans Mueller', 'Germany'),
            ('Anatolia Foods Export Co.', 'Emre Yildiz', 'Turkey'),
            ('Pacific Timber & Lumber Inc.', 'John Reyes', 'Philippines'),
        ]
        suppliers = []
        for company, owner, country in suppliers_data:
            s, _ = Supplier.objects.get_or_create(
                company_name=company, defaults=dict(
                    owner_name=owner, phone='+00-000-0000', email=f"{owner.split()[0].lower()}@{company.split()[0].lower()}.com",
                    country=country, address=f"Industrial Zone, {country}", gst_vat=f"GST{random.randint(100000,999999)}",
                    status='ACTIVE'))
            suppliers.append(s)

        self.stdout.write("Creating customers...")
        customers_data = [
            ('Meridian Retail Group', 'Sophia Bennett', 'United States'),
            ('Nordic Home Essentials AB', 'Erik Johansson', 'Sweden'),
            ('Al Fahad Trading LLC', 'Yousef Al Fahad', 'United Arab Emirates'),
            ('Sakura Import Co.', 'Yuki Tanaka', 'Japan'),
            ('Cape Trading Partners', 'Thabo Nkosi', 'South Africa'),
        ]
        customers = []
        for company, owner, country in customers_data:
            c, _ = Customer.objects.get_or_create(
                company_name=company, defaults=dict(
                    owner_name=owner, phone='+00-000-0000', email=f"{owner.split()[0].lower()}@{company.split()[0].lower()}.com",
                    country=country, address=f"Business Bay, {country}", status='ACTIVE'))
            customers.append(c)

        self.stdout.write("Creating products...")
        products_data = [
            ('Bluetooth Wireless Earbuds', 'Electronics', '8518.30', 'PCS', 8.5, 18.0, 500, 50),
            ('Cotton Bedsheet Set (Queen)', 'Textiles', '6302.31', 'SET', 6.2, 14.5, 800, 100),
            ('CNC Precision Gear Assembly', 'Machinery', '8483.40', 'PCS', 42.0, 78.0, 120, 20),
            ('Dried Apricot Premium Grade', 'Food & Beverage', '0813.10', 'KG', 3.1, 6.4, 2000, 200),
            ('Teak Wood Plank (2m)', 'Timber', '4407.29', 'PCS', 15.0, 27.5, 300, 40),
            ('LED Smart Bulb 9W', 'Electronics', '8539.50', 'PCS', 1.8, 4.2, 1500, 150),
            ('Organic Cotton T-Shirt', 'Textiles', '6109.10', 'PCS', 2.4, 5.9, 3000, 300),
            ('Steel Bearing Unit', 'Machinery', '8482.10', 'PCS', 5.6, 11.0, 900, 80),
        ]
        products = []
        for name, category, hs, unit, pp, sp, stock, minstock in products_data:
            p, _ = Product.objects.get_or_create(
                name=name, defaults=dict(
                    category=category, hs_code=hs, unit=unit, purchase_price=pp, selling_price=sp,
                    supplier=random.choice(suppliers), country=random.choice(suppliers).country,
                    warehouse=random.choice(['Warehouse A', 'Warehouse B', 'Warehouse C']),
                    minimum_stock=minstock, current_stock=stock, status='ACTIVE',
                    description=f"{name} sourced for international trade."))
            products.append(p)

        self.stdout.write("Creating import & export orders (last 6 months)...")
        today = date.today()
        for i in range(30):
            months_back = random.randint(0, 5)
            order_date = (today.replace(day=1) - timedelta(days=months_back * 30)) + timedelta(days=random.randint(0, 27))
            product = random.choice(products)
            supplier = product.supplier or random.choice(suppliers)
            qty = random.randint(20, 400)
            io = ImportOrder.objects.create(
                supplier=supplier, supplier_owner=supplier.owner_name, country=supplier.country,
                invoice_number=f"INV-{random.randint(10000,99999)}", container_number=f"CTNR-{random.randint(1000,9999)}",
                shipping_company=random.choice(['Maersk Line', 'MSC', 'CMA CGM', 'Evergreen Marine']),
                product=product, quantity=qty, price=product.purchase_price, currency='USD',
                import_date=order_date, arrival_date=order_date + timedelta(days=random.randint(10, 30)),
                payment_status=random.choice(['PAID', 'PAID', 'PENDING', 'PARTIAL']),
                created_by=random.choice(employees + [manager]),
            )
            if io.payment_status == 'PAID':
                Payment.objects.create(direction='OUTGOING', import_order=io, amount=io.total_cost, currency='USD',
                                        method=random.choice(['BANK_TRANSFER', 'LC']), status='PAID',
                                        payment_date=io.import_date + timedelta(days=2), recorded_by=manager)

        for i in range(30):
            months_back = random.randint(0, 5)
            order_date = (today.replace(day=1) - timedelta(days=months_back * 30)) + timedelta(days=random.randint(0, 27))
            product = random.choice(products)
            customer = random.choice(customers)
            qty = random.randint(10, 200)
            eo = ExportOrder.objects.create(
                customer=customer, owner_name=customer.owner_name, country=customer.country,
                product=product, quantity=qty, selling_price=product.selling_price,
                shipment_date=order_date, expected_delivery=order_date + timedelta(days=random.randint(7, 25)),
                payment_status=random.choice(['PAID', 'PAID', 'PENDING', 'PARTIAL']),
                shipping_company=random.choice(['DHL Global Forwarding', 'FedEx Trade Networks', 'Kuehne+Nagel']),
                tracking_number=f"TRK{random.randint(100000,999999)}",
                created_by=random.choice(employees + [manager]),
            )
            if eo.payment_status == 'PAID':
                Payment.objects.create(direction='INCOMING', export_order=eo, amount=eo.total_price, currency='USD',
                                        method=random.choice(['BANK_TRANSFER', 'ONLINE']), status='PAID',
                                        payment_date=eo.shipment_date + timedelta(days=3), recorded_by=manager)

        self.stdout.write("Creating a couple of pending inventory approval requests...")
        for _ in range(3):
            InventoryRequest.objects.get_or_create(
                product=random.choice(products), request_type=random.choice(['ADD', 'REMOVE']),
                quantity=random.randint(10, 60), reason='Routine warehouse stock adjustment.',
                requested_by=random.choice(employees), status='PENDING')

        self.stdout.write(self.style.SUCCESS(
            "\nSeed data created successfully!\n"
            "  Owner:    owner@ / Owner@123\n"
            "  Manager:  manager1 / Manager@123\n"
            "  Employee: employee1 / Employee@123\n"
            "  Employee: employee2 / Employee@123\n"
        ))
