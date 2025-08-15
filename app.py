from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, EqualTo
import pandas as pd
import json
import os
import re
from datetime import datetime, timedelta
from dateutil.parser import parse
import plotly.graph_objs as go
import plotly.utils
# import weasyprint
from io import BytesIO
import tempfile
import numpy as np
import ollama

app = Flask(__name__)

# Database configuration - use PostgreSQL on Render, SQLite locally
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL:
    # Production: Use PostgreSQL on Render
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
else:
    # Development: Use SQLite
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Database Models
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(60), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    keywords = db.Column(db.Text)  # JSON string of keywords for auto-categorization
    color = db.Column(db.String(7), default='#3498db')  # Hex color
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    user = db.relationship('User', backref='categories')
    
    # Unique constraint per user
    __table_args__ = (db.UniqueConstraint('name', 'user_id', name='_user_category_uc'),)
    
class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    category = db.relationship('Category', backref='expenses')
    is_auto_categorized = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    user = db.relationship('User', backref='expenses')

# Auto-categorization system
class ExpenseCategorizer:
    def __init__(self):
        self.category_keywords = {
            'Food & Dining': ['restaurant', 'pizza', 'starbucks', 'mcdonalds', 'burger', 'cafe', 'food', 'dining', 'doordash', 'ubereats', 'grubhub'],
            'Groceries': ['grocery', 'walmart', 'target', 'costco', 'safeway', 'kroger', 'whole foods', 'trader joe'],
            'Transportation': ['gas', 'uber', 'lyft', 'taxi', 'bus', 'train', 'parking', 'shell', 'chevron', 'exxon'],
            'Shopping': ['amazon', 'ebay', 'store', 'mall', 'shop', 'retail', 'clothing', 'shoes'],
            'Utilities': ['electric', 'water', 'gas bill', 'internet', 'phone', 'cable', 'utility'],
            'Entertainment': ['movie', 'netflix', 'spotify', 'gym', 'theater', 'concert', 'game'],
            'Healthcare': ['doctor', 'hospital', 'pharmacy', 'medical', 'dental', 'cvs', 'walgreens'],
            'Other': []
        }
    
    def categorize(self, description):
        description_lower = description.lower()
        for category, keywords in self.category_keywords.items():
            if any(keyword in description_lower for keyword in keywords):
                return category
        return 'Other'

categorizer = ExpenseCategorizer()

# AI Description Cleaner
class ExpenseDescriptionCleaner:
    def __init__(self):
        self.model = "llama3.2:1b"  # Lightweight model for 8GB Mac
        self.ollama_available = not os.environ.get('OLLAMA_DISABLE', '').lower() in ['true', '1', 'yes']
        
    def clean_description(self, messy_description):
        """Clean up messy bank transaction descriptions using AI"""
        # Skip AI if disabled (like on Render)
        if not self.ollama_available:
            return self._simple_cleanup(messy_description)
            
        try:
            prompt = f"""Clean up this bank transaction description to make it human-readable. 
Keep it short (under 50 characters) and focus on what was actually purchased or the merchant name.

Examples:
- "AMZN MKTP US*2X3Y4Z123" → "Amazon Purchase"
- "SQ *CORNER COFFEE 123 NEW YORK" → "Corner Coffee"
- "TST* UBER TRIP*2B3C4D" → "Uber Ride"
- "PAYPAL *NETFLIX.COM" → "Netflix Subscription"
- "WM SUPERCENTER #1234" → "Walmart"

Transaction: "{messy_description}"
Cleaned description:"""

            response = ollama.chat(
                model=self.model,
                messages=[{
                    'role': 'user',
                    'content': prompt
                }],
                options={
                    'temperature': 0.1,  # Low temperature for consistent results
                    'num_predict': 50,   # Short responses
                }
            )
            
            cleaned = response['message']['content'].strip()
            
            # Remove quotes if the AI added them
            cleaned = cleaned.strip('"\'')
            
            # Fallback if AI response is too long or seems invalid
            if len(cleaned) > 100 or len(cleaned) < 3:
                return self._simple_cleanup(messy_description)
                
            return cleaned
            
        except Exception as e:
            print(f"AI cleanup failed: {e}")
            # Fallback to simple regex-based cleanup
            return self._simple_cleanup(messy_description)
    
    def _simple_cleanup(self, description):
        """Fallback simple cleanup without AI"""
        # Remove common bank codes and clean up
        cleaned = description.upper()
        
        # Remove common prefixes/suffixes
        patterns = [
            r'DEBIT CARD PURCHASE\s*',
            r'TST\*\s*',
            r'SQ\s*\*\s*',
            r'PAYPAL\s*\*\s*',
            r'AMZN MKTP US\*[A-Z0-9]*\s*',
            r'#\d+.*',  # Remove numbers after #
            r'\d{4,}',  # Remove long numbers
            r'[A-Z0-9]{6,}',  # Remove long codes
        ]
        
        for pattern in patterns:
            cleaned = re.sub(pattern, '', cleaned)
        
        # Clean up spacing and capitalize properly
        cleaned = ' '.join(cleaned.split())
        cleaned = cleaned.title()
        
        return cleaned[:50]  # Limit length

ai_cleaner = ExpenseDescriptionCleaner()

# Forms
class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField('Email', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', 
                                   validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Sign Up')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log In')

# Routes
@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        # Check if user already exists
        existing_user = User.query.filter_by(email=form.email.data).first()
        if existing_user:
            flash('Email already registered. Please log in.', 'danger')
            return redirect(url_for('login'))
        
        # Create new user
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, 
                   email=form.email.data, 
                   password_hash=hashed_password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and bcrypt.check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=True)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Login failed. Please check email and password.', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/api/upload', methods=['POST'])
@login_required
def upload_csv():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    try:
        # Read CSV
        df = pd.read_csv(file)
        
        # Try to detect common CSV formats
        date_columns = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]
        amount_columns = [col for col in df.columns if 'amount' in col.lower() or 'debit' in col.lower() or 'credit' in col.lower()]
        desc_columns = [col for col in df.columns if 'desc' in col.lower() or 'memo' in col.lower() or 'transaction' in col.lower()]
        
        if not date_columns or not amount_columns or not desc_columns:
            return jsonify({'error': 'CSV format not recognized. Please ensure columns for date, amount, and description exist.'}), 400
        
        date_col = date_columns[0]
        amount_col = amount_columns[0]
        desc_col = desc_columns[0]
        
        processed_count = 0
        for _, row in df.iterrows():
            try:
                date_str = str(row[date_col])
                amount = float(str(row[amount_col]).replace('$', '').replace(',', ''))
                description = str(row[desc_col])
                
                # Skip positive amounts (deposits)
                if amount > 0:
                    continue
                
                amount = abs(amount)  # Make negative amounts positive
                
                # Parse date
                try:
                    expense_date = parse(date_str).date()
                except:
                    continue
                
                # Auto-categorize
                category_name = categorizer.categorize(description)
                category = Category.query.filter_by(name=category_name, user_id=current_user.id).first()
                if not category:
                    category = Category(name=category_name, user_id=current_user.id)
                    db.session.add(category)
                    db.session.flush()
                
                # Check if expense already exists for this user
                existing = Expense.query.filter_by(
                    date=expense_date,
                    description=description,
                    amount=amount,
                    user_id=current_user.id
                ).first()
                
                if not existing:
                    expense = Expense(
                        date=expense_date,
                        description=description,
                        amount=amount,
                        category_id=category.id,
                        user_id=current_user.id,
                        is_auto_categorized=True
                    )
                    db.session.add(expense)
                    processed_count += 1
            except Exception as e:
                continue
        
        db.session.commit()
        return jsonify({'message': f'Successfully processed {processed_count} expenses'})
    
    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@app.route('/api/expenses')
@login_required
def get_expenses():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    return jsonify([{
        'id': e.id,
        'date': e.date.isoformat(),
        'description': e.description,
        'amount': e.amount,
        'category': e.category.name if e.category else 'Uncategorized',
        'category_color': e.category.color if e.category else '#cccccc'
    } for e in expenses])

@app.route('/api/expenses/<int:expense_id>', methods=['PUT'])
@login_required
def update_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    data = request.json
    
    if 'category' in data:
        category = Category.query.filter_by(name=data['category'], user_id=current_user.id).first()
        if not category:
            category = Category(name=data['category'], user_id=current_user.id)
            db.session.add(category)
            db.session.flush()
        expense.category_id = category.id
        expense.is_auto_categorized = False
    
    db.session.commit()
    return jsonify({'message': 'Expense updated'})

@app.route('/api/expenses/<int:expense_id>/clean-description', methods=['POST'])
@login_required
def clean_expense_description(expense_id):
    """Use AI to clean up the expense description"""
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    
    try:
        # Get the cleaned description from AI
        cleaned_description = ai_cleaner.clean_description(expense.description)
        
        # Update the expense
        expense.description = cleaned_description
        db.session.commit()
        
        return jsonify({
            'success': True,
            'cleaned_description': cleaned_description,
            'message': 'Description cleaned successfully!'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to clean description: {str(e)}'
        }), 500

@app.route('/api/analytics/spending-by-category')
@login_required
def spending_by_category():
    expenses = db.session.query(
        Category.name,
        Category.color,
        db.func.sum(Expense.amount).label('total')
    ).join(Expense).filter(Expense.user_id == current_user.id).group_by(Category.id).all()
    
    data = [{
        'category': e.name,
        'amount': float(e.total),
        'color': e.color
    } for e in expenses]
    
    return jsonify(data)

@app.route('/api/analytics/monthly-trends')
@login_required
def monthly_trends():
    # Get last 12 months of data
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=365)
    
    expenses = Expense.query.filter(Expense.date >= start_date, Expense.user_id == current_user.id).all()
    
    # Group by month
    monthly_data = {}
    for expense in expenses:
        month_key = expense.date.strftime('%Y-%m')
        if month_key not in monthly_data:
            monthly_data[month_key] = 0
        monthly_data[month_key] += expense.amount
    
    # Fill in missing months with 0
    result = []
    current_date = start_date.replace(day=1)
    while current_date <= end_date:
        month_key = current_date.strftime('%Y-%m')
        result.append({
            'month': month_key,
            'amount': monthly_data.get(month_key, 0)
        })
        # Move to next month
        if current_date.month == 12:
            current_date = current_date.replace(year=current_date.year + 1, month=1)
        else:
            current_date = current_date.replace(month=current_date.month + 1)
    
    return jsonify(result)

@app.route('/api/analytics/insights')
@login_required
def get_insights():
    insights = []
    
    # Get recent expenses (last 30 days)
    recent_date = datetime.now().date() - timedelta(days=30)
    recent_expenses = Expense.query.filter(Expense.date >= recent_date, Expense.user_id == current_user.id).all()
    
    if recent_expenses:
        # Calculate average daily spending
        total_recent = sum(e.amount for e in recent_expenses)
        avg_daily = total_recent / 30
        
        # Find unusually high spending days
        daily_spending = {}
        for expense in recent_expenses:
            date_str = expense.date.isoformat()
            if date_str not in daily_spending:
                daily_spending[date_str] = 0
            daily_spending[date_str] += expense.amount
        
        high_spending_days = [
            (date, amount) for date, amount in daily_spending.items() 
            if amount > avg_daily * 2
        ]
        
        if high_spending_days:
            for date, amount in high_spending_days[:3]:  # Top 3
                insights.append({
                    'type': 'high_spending',
                    'title': 'High Spending Day',
                    'description': f'You spent ${amount:.2f} on {date}, which is {amount/avg_daily:.1f}x your daily average',
                    'severity': 'warning'
                })
        
        # Category insights
        category_totals = {}
        for expense in recent_expenses:
            cat_name = expense.category.name if expense.category else 'Uncategorized'
            if cat_name not in category_totals:
                category_totals[cat_name] = 0
            category_totals[cat_name] += expense.amount
        
        if category_totals:
            top_category = max(category_totals.items(), key=lambda x: x[1])
            insights.append({
                'type': 'top_category',
                'title': 'Top Spending Category',
                'description': f'Your highest spending category this month is {top_category[0]} at ${top_category[1]:.2f}',
                'severity': 'info'
            })
        
        # Budget suggestions
        if avg_daily > 50:
            insights.append({
                'type': 'budget_suggestion',
                'title': 'Budget Recommendation',
                'description': f'Your daily average of ${avg_daily:.2f} suggests a monthly budget of ${avg_daily * 30:.2f}',
                'severity': 'info'
            })
    
    return jsonify(insights)

@app.route('/api/export/pdf')
@login_required
def export_pdf():
    # Get data for CSV export instead of PDF due to dependency issues
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    
    # Create CSV content
    csv_content = "Date,Description,Category,Amount\n"
    for expense in expenses:
        csv_content += f"{expense.date},{expense.description.replace(',', ';')},{expense.category.name if expense.category else 'Uncategorized'},{expense.amount}\n"
    
    # Create a BytesIO object
    buffer = BytesIO()
    buffer.write(csv_content.encode('utf-8'))
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f'expense_report_{datetime.now().strftime("%Y%m%d")}.csv',
        mimetype='text/csv'
    )

@app.route('/api/sample-data', methods=['POST'])
@login_required
def generate_sample_data():
    try:
        # Clear existing data safely for current user only
        db.session.query(Expense).filter_by(user_id=current_user.id).delete()
        db.session.query(Category).filter_by(user_id=current_user.id).delete()
        db.session.commit()
        
        # Create categories
        categories_data = [
            ('Food & Dining', '#e74c3c'),
            ('Groceries', '#2ecc71'),
            ('Transportation', '#3498db'),
            ('Shopping', '#9b59b6'),
            ('Utilities', '#f39c12'),
            ('Entertainment', '#1abc9c'),
            ('Healthcare', '#e67e22'),
            ('Other', '#95a5a6')
        ]
        
        categories = {}
        for name, color in categories_data:
            cat = Category(name=name, color=color, user_id=current_user.id)
            db.session.add(cat)
            db.session.flush()
            categories[name] = cat
        
        # Commit categories first
        db.session.commit()
        
        # Generate sample expenses (mix of clean and messy descriptions)
        import random
        sample_expenses = [
            # Clean descriptions
            ('Starbucks Coffee', 'Food & Dining', 5.75),
            ('Walmart Groceries', 'Groceries', 87.23),
            ('Shell Gas Station', 'Transportation', 45.00),
            ('Amazon Purchase', 'Shopping', 29.99),
            ('Netflix Subscription', 'Entertainment', 15.99),
            ('CVS Pharmacy', 'Healthcare', 32.50),
            ('Target Shopping', 'Shopping', 67.88),
            ('Movie Theater', 'Entertainment', 24.00),
            
            # Messy bank descriptions to test AI cleanup
            ('AMZN MKTP US*2X3Y4Z123 AMZN.COM/BILL', 'Shopping', 34.99),
            ('SQ *CORNER COFFEE 123 NEW YORK NY', 'Food & Dining', 4.50),
            ('TST* UBER TRIP*2B3C4D SAN FRANCISCO', 'Transportation', 18.75),
            ('PAYPAL *NETFLIX.COM 4029357733 CA', 'Entertainment', 15.99),
            ('WM SUPERCENTER #1234 PURCHASE', 'Groceries', 112.34),
            ('DEBIT CARD PURCHASE MCDONALD\'S #12345', 'Food & Dining', 8.99),
            ('CHECKCARD 1234 CHEVRON 00012345 PUMP# 03', 'Transportation', 45.00),
            ('ACH ELECTRONIC CREDIT PAYROLL DEP', 'Other', 2500.00),
            ('RECURRING PAYMENT AUTHORIZED PG&E EBPP', 'Utilities', 125.45),
            ('APPLE.COM/BILL 866-712-7753 CA VISA', 'Shopping', 2.99),
            ('SPOTIFY USA 877-778-6457 NY MONTHLY', 'Entertainment', 9.99),
            ('ATM WITHDRAWAL BANK OF AMERICA #4567', 'Other', 60.00),
            ('ZELLE PAYMENT TO JOHN DOE', 'Other', 25.00),
            ('VENMO PAYMENT 1234567890', 'Other', 15.00)
        ]
        
        # Generate expenses for last 60 days
        for i in range(60):
            expense_date = datetime.now().date() - timedelta(days=i)
            
            # Add 1-4 random expenses per day
            num_expenses = random.randint(1, 4)
            for _ in range(num_expenses):
                desc, cat_name, base_amount = random.choice(sample_expenses)
                amount = base_amount * random.uniform(0.7, 1.3)  # Add some variation
                
                expense = Expense(
                    date=expense_date,
                    description=desc + f' #{random.randint(100, 999)}',
                    amount=round(amount, 2),
                    category_id=categories[cat_name].id,
                    user_id=current_user.id,
                    is_auto_categorized=True
                )
                db.session.add(expense)
        
        # Commit all expenses
        db.session.commit()
        return jsonify({'message': 'Sample data generated successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to generate sample data: {str(e)}'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    # Use different settings for development vs production
    if os.environ.get('RENDER'):
        # Production on Render
        port = int(os.environ.get('PORT', 10000))
        app.run(host='0.0.0.0', port=port, debug=False)
    else:
        # Development
        app.run(debug=True, port=5001, host='0.0.0.0')